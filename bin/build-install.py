"""Staged local installation used by install.sh and build-config sync.

Only recorded paths are owned. Journals contain exact before/after states and
are deliberately recoverable, not a claim of cross-directory atomicity.
"""
import argparse
import base64
import copy
import hashlib
import json
import os
from pathlib import Path
import runpy
import shlex
import shutil
import subprocess
import sys
import tempfile


# sha256 of the hand-made ~/.local/bin/scratch-done the installer may replace.
HAND_MADE_SCRATCH_DONE = {"389a0a77a81e97b6e39f823d808885d4c07ca95cdd6f8c69f7e0194836611efd"}


def absolute(path):
    # Resolve parents, never follow the final managed symlink.
    path = Path(path).expanduser().absolute()
    return path.parent.resolve() / path.name


def encoded(data, mode=0o644):
    return {"kind": "file", "data": base64.b64encode(data).decode(), "mode": mode}


def read(path):
    if path.is_symlink():
        return {"kind": "link", "target": os.readlink(path)}
    if not path.exists():
        return {"kind": "absent"}
    if path.is_dir():
        return {"kind": "directory"}
    return encoded(path.read_bytes(), path.stat().st_mode & 0o777)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def put(path, value):
    if value["kind"] == "directory":
        if path.is_symlink():
            path.unlink()
            if os.environ.get("BUILD_OS_INSTALL_INTERRUPT_DIRECTORY_PATH") == str(path):
                os._exit(87)
        path.mkdir(parents=True, exist_ok=True)
        return
    if path.is_dir() and not path.is_symlink():
        path.rmdir()  # Never recursively delete user content.
    if value["kind"] == "absent":
        if path.exists() or path.is_symlink():
            path.unlink()
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".build-os-", dir=path.parent)
    try:
        if value["kind"] == "link":
            os.close(fd)
            os.unlink(temporary)
            os.symlink(value["target"], temporary)
        else:
            with os.fdopen(fd, "wb") as stream:
                stream.write(base64.b64decode(value["data"]))
                stream.flush()
                os.fsync(stream.fileno())
            os.chmod(temporary, value["mode"])
        if os.environ.get("BUILD_OS_INSTALL_FAIL_PUBLISH_PATH") == str(path):
            raise ValueError(f"injected failure before atomic publication: {path}")
        os.replace(temporary, path)
    finally:
        if os.path.lexists(temporary):
            os.unlink(temporary)


def save(path, data):
    put(path, encoded((json.dumps(data, indent=2, sort_keys=True) + "\n").encode(), 0o600))


def load(path, default):
    if not path.exists():
        return default
    data = json.loads(path.read_text())
    if not isinstance(data, dict) or type(data.get("schemaVersion")) is not int or data["schemaVersion"] != 1:
        raise ValueError(f"invalid versioned record: {path}")
    return data


def validate_value(value):
    if not isinstance(value, dict) or not isinstance(value.get("kind"), str) or value["kind"] not in {"file", "link", "absent", "directory"}:
        raise ValueError("invalid file-state record")
    if value["kind"] == "file":
        if type(value.get("mode")) is not int or not 0 <= value["mode"] <= 0o777:
            raise ValueError("invalid file mode record")
        if not isinstance(value.get("data"), str):
            raise ValueError("invalid file bytes record")
        base64.b64decode(value["data"], validate=True)
    if value["kind"] == "link" and not isinstance(value.get("target"), str):
        raise ValueError("invalid link record")


def validate_record(data):
    if not isinstance(data.get("owned"), dict):
        raise ValueError("ownership record needs an owned mapping")
    for path, record in data["owned"].items():
        if not Path(path).is_absolute() or not isinstance(record, dict) or not isinstance(record.get("generated"), dict):
            raise ValueError("invalid ownership entry")
        validate_value(record["generated"])
        validate_value(record.get("previous"))
        if record.get("digest") != digest(record["generated"]):
            raise ValueError("ownership digest mismatch")


def recover(config, rollback=False, dry_run=False):
    if rollback and (config / "pending-transaction.json").exists():
        raise ValueError("interrupted transaction pending; recover before rollback")
    journal_path = config / ("last-transaction.json" if rollback else "pending-transaction.json")
    journal = load(journal_path, None)
    if journal is None:
        print("no transaction to recover" if not rollback else "no transaction to roll back")
        return 0
    operations = journal.get("operations")
    if not isinstance(operations, list):
        raise ValueError("invalid transaction operations")
    for operation in operations:
        if not isinstance(operation, dict) or not isinstance(operation.get("path"), str):
            raise ValueError("invalid transaction operation")
        validate_value(operation.get("before"))
        validate_value(operation.get("after"))
    # Validate the entire reverse operation before changing a single path.
    hidden = [Path(op["path"]) for op in operations
              if op["before"]["kind"] == "link" and op["after"]["kind"] == "directory"
              and (read(Path(op["path"])) == op["before"] or (not rollback and read(Path(op["path"]))["kind"] == "absent"))]
    visible = [op for op in operations if not any(parent in Path(op["path"]).parents for parent in hidden)]
    for operation in visible:
        path = Path(operation["path"])
        intermediate = (not rollback and operation["before"]["kind"] == "link"
                        and operation["after"]["kind"] == "directory" and read(path)["kind"] == "absent")
        if not path.is_absolute() or (not intermediate and read(path) not in (operation["before"], operation["after"])):
            raise ValueError(f"recovery conflict: {path}; preserve edits and reconcile explicitly")
    # A migrated directory can revert to its prior link only if no user-added
    # children would be hidden or obstruct reversal. Check before all writes.
    recorded = {op["path"] for op in operations}
    for operation in visible:
        path = Path(operation["path"])
        if operation["before"]["kind"] == "link" and operation["after"]["kind"] == "directory" and read(path)["kind"] == "directory":
            if any(str(child) not in recorded for child in path.iterdir()):
                raise ValueError(f"recovery conflict: unrecorded content in {path}")
    if dry_run:
        print(f"dry-run: reverse {len(operations)} transaction operations")
        return 0
    for operation in reversed(visible):
        path = Path(operation["path"])
        if read(path) != operation["before"]:
            put(path, operation["before"])
    journal_path.unlink()
    print("rolled back" if rollback else "recovered previous installation")
    return 0


class Transaction:
    def __init__(self, state_path, source_version, legacy=None):
        self.path = state_path
        self.old = load(state_path, {"schemaVersion": 1, "owned": {}})
        validate_record(self.old)
        self.state = copy.deepcopy(self.old)
        self.version = source_version
        self.operations = []
        self.legacy = legacy or {"outputs": {}}
        if not isinstance(self.legacy.get("outputs"), dict):
            raise ValueError("legacy manifest needs outputs mapping")
        self.virtual = {}

    def operation(self, path, after):
        key = str(path)
        before = self.virtual.get(key, read(path))
        if before != after:
            self.operations.append({"path": key, "before": before, "after": after})
            self.virtual[key] = after

    def trusted(self, path, actual):
        baseline = self.legacy["outputs"].get(str(path))
        # External, previously recorded SHA256, never generated from unknown bytes.
        return baseline == digest(actual)

    def manage(self, path, after, origin, writable=False):
        key = str(path)
        actual = self.virtual.get(key, read(path))
        record = self.old["owned"].get(key)
        if record:
            if actual != record["generated"]:
                raise ValueError(f"edited managed file conflict: {path}; original retained; reconcile before sync/removal")
        elif actual["kind"] != "absent" and not self.trusted(path, actual):
            raise ValueError(f"unowned conflict: {path}; original retained; supply a trusted prior --legacy-manifest or relocate explicitly")
        self.operation(path, after)
        if not writable:
            self.state["owned"][key] = {"generated": after, "digest": digest(after),
                                        "origin": origin, "sourceVersion": self.version,
                                        "previous": record["previous"] if record else actual}

    def missing(self, path, content, mode=0o600):
        if read(path)["kind"] == "absent":
            self.operation(path, encoded(content, mode))

    def remove(self, keys):
        for key in keys:
            record = self.old["owned"][key]
            self.manage(Path(key), record["previous"], record["origin"])
            del self.state["owned"][key]

    def commit(self, dry_run=False):
        # Include state in the journal so recovery restores provenance too.
        if self.state != self.old:
            self.operation(self.path, encoded((json.dumps(self.state, indent=2, sort_keys=True) + "\n").encode(), 0o600))
        if not self.operations:
            print("unchanged: 0 operations")
            return 0
        if dry_run:
            print(f"dry-run: {len(self.operations)} operations; no files changed")
            return 0
        config = self.path.parent
        pending = config / "pending-transaction.json"
        save(pending, {"schemaVersion": 1, "operations": self.operations})
        try:
            for index, operation in enumerate(self.operations, 1):
                path = Path(operation["path"])
                if read(path) != operation["before"]:
                    raise ValueError(f"concurrent modification conflict: {path}")
                put(path, operation["after"])
                # Test seams exercise real publication and persisted recovery.
                if os.environ.get("BUILD_OS_INSTALL_INTERRUPT_AFTER") == str(index):
                    os._exit(86)
                if os.environ.get("BUILD_OS_INSTALL_FAIL_AFTER") == str(index):
                    raise ValueError(f"injected activation failure after {index}")
        except BaseException:
            recover(config)
            raise
        os.replace(pending, config / "last-transaction.json")
        print(f"activated: {len(self.operations)} operations")
        return 0


def source_files(source):
    manifest = source / ".build-os-snapshot.json"
    recorded = load(manifest, None) if manifest.exists() else None
    if recorded is not None:
        if not isinstance(recorded.get("files"), dict):
            raise ValueError("invalid snapshot manifest")
        names = list(recorded["files"])
    else:
        result = subprocess.run(["git", "-C", str(source), "ls-files", "-z"], capture_output=True, check=True)
        names = result.stdout.decode().split("\0")
    allowed = {"AGENTS.md", "CLAUDE.md", "install.sh"}
    files = {}
    for raw in names:
        if not isinstance(raw, str) or Path(raw).is_absolute() or ".." in Path(raw).parts:
            raise ValueError("invalid snapshot relative path")
        if not raw:
            continue
        rel = Path(raw)
        if raw not in allowed and rel.parts[0] not in {"bin", "build", "commands", "adapters", "templates"}:
            continue
        if any(part in {"__pycache__", ".venv"} for part in rel.parts) or raw in {"build/config.yaml", "build/memory/collaboration.md"}:
            continue
        path = source / rel
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"snapshot source must be a tracked regular file: {path}")
        files[raw] = read(path)
        if recorded is not None and recorded["files"][raw] != digest(files[raw]):
            raise ValueError(f"snapshot input integrity conflict: {path}")
    if recorded is not None and recorded.get("sourceVersion") != digest(files):
        raise ValueError("snapshot manifest source version mismatch")
    for required in ("bin/build-boundary", "bin/build-config", "bin/build-install.py", "bin/new-project", "build/runtime.md", "templates/project-agents.md"):
        if required not in files:
            raise ValueError(f"missing tracked snapshot input: {required}")
    return files


def stage_snapshot(source, core, files, dry_run):
    version = digest(files)
    snapshot = core.parent / ("." + core.name + "-snapshots") / version
    if snapshot.exists():
        actual = {str(p.relative_to(snapshot)): read(p) for p in snapshot.rglob("*") if (p.is_file() or p.is_symlink()) and p != snapshot / ".build-os-snapshot.json"}
        manifest = load(snapshot / ".build-os-snapshot.json", None)
        if actual != files or manifest != {"schemaVersion": 1, "sourceVersion": version, "files": {rel: digest(value) for rel, value in files.items()}}:
            raise ValueError(f"snapshot integrity conflict: {snapshot}")
    elif not dry_run:
        snapshot.parent.mkdir(parents=True, exist_ok=True)
        temporary = Path(tempfile.mkdtemp(prefix=".stage-", dir=snapshot.parent))
        try:
            for rel, value in files.items():
                put(temporary / rel, value)
            save(temporary / ".build-os-snapshot.json", {"schemaVersion": 1, "sourceVersion": version,
                                                       "files": {rel: digest(value) for rel, value in files.items()}})
            temporary.rename(snapshot)
        finally:
            if temporary.exists():
                shutil.rmtree(temporary)
    return version, snapshot


def input_text(files, relative):
    if relative not in files:
        raise ValueError(f"missing tracked snapshot input: {relative}")
    return base64.b64decode(files[relative]["data"]).decode("utf-8")


def require_owned_global(api, path, expected, origin):
    record = load(api["config_home"]() / "installation.json", {"schemaVersion": 1, "owned": {}})
    validate_record(record)
    owned = record["owned"].get(str(path))
    if not owned or owned.get("origin") != origin or owned["generated"] != expected or read(path) != expected:
        raise ValueError(f"global discovery conflict: {path}; only unchanged recorded shared output can replace project discovery; reconcile explicitly")


def can_retire(path, owned, origin):
    """Automatic discovery reconciliation may only remove unchanged own output.

    A previous file/link is ambiguous even when its name differs. Explicit
    remove/rollback and Claude command retirement keep their restoration rules.
    """
    record = (owned or {}).get(str(path))
    return bool(record and record.get("origin") == origin
                and record["previous"]["kind"] == "absent"
                and read(path) == record["generated"])


def require_retirement(path, owned, origin):
    if str(path) not in (owned or {}) and read(path)["kind"] == "absent":
        return  # No local output or recorded retirement to reconcile.
    if not can_retire(path, owned, origin):
        raise ValueError(f"unsafe automatic retirement conflict: {path}; original retained; reconcile ownership/origin/current/previous state explicitly")


def retirement_origin(path, shared_root, native_root):
    """Expected canonical origin comes from the artifact, never its old label."""
    if path.name == "SKILL.md" and path.parent.parent == shared_root and path.parent.name.startswith("build-os-"):
        return f"commands/{path.parent.name.removeprefix('build-os-')}.md"
    if path == shared_root / "build-os-approve/agents/openai.yaml":
        return "adapters/codex/entrypoints.json"
    if path.parent == native_root and path.suffix == ".toml":
        return "adapters/codex/role-instructions.md"
    raise ValueError(f"unexpected automatic retirement conflict: {path}; original retained; reconcile artifact origin explicitly")


def projection(api, targets, scope, global_path=None, files=None, owned=None):
    source = api["repo_root"]()
    contents = None if files is None else {
        source / relative: input_text(files, relative) for relative in files
        if Path(relative).parent == Path("commands") and Path(relative).suffix == ".md"
    }
    skills = api["read_skills"](source / "commands", contents)
    if not skills:
        raise ValueError("no canonical skills found")
    metadata_text = input_text(files, "adapters/claude/entrypoints.json") if files is not None and "claude" in targets else None
    metadata = api["load_claude_entrypoint_metadata"](metadata_text) if "claude" in targets else None
    codex = None
    if "codex" in targets:
        binding_text = input_text(files, "adapters/codex/entrypoints.json") if files is not None else None
        role_text = input_text(files, "adapters/codex/role-instructions.md") if files is not None else None
        codex = api["load_codex_bindings"](binding_text, role_text)
    global_cfg = api["load_yaml_file"](global_path or api["global_config_path"]())
    project_cfg = api["load_yaml_file"](api["project_config_path"]()) if scope == "project" else {}
    outputs = {}
    warning = False
    original_harness = api["resolve_model"].__globals__["HARNESS"]
    try:
        for harness in targets:
            api["resolve_model"].__globals__["HARNESS"] = harness
            # Validate both scopes before publication even if no override applies.
            layers, errors = api["selected_layers"](global_cfg, project_cfg, scope)
            if errors:
                raise ValueError("; ".join(errors))
            for name, meta in skills.items():
                model, selected = api["resolve_model"](name, meta["bucket"], global_cfg, project_cfg, scope)
                if selected != "(session model)" and api["validate_model"](model, selected):
                    model, warning = "inherit", True
                if harness == "claude":
                    if scope == "project":
                        global_model, _ = api["resolve_model"](name, meta["bucket"], global_cfg, {}, "global")
                        if model == global_model:
                            continue
                    content = api["_build_managed_content"](meta, model, metadata)
                    root = api["project_commands_dir"]() if scope == "project" else api["global_commands_dir"]()
                    path = root / f"{name}.md"
                else:
                    # One shared neutral skill, regardless of mixed Codex/Pi selection.
                    root = Path.cwd() if scope == "project" else Path.home()
                    path = root / ".agents/skills" / f"build-os-{name}" / "SKILL.md"
                    fm = {"name": f"build-os-{name}", "description": str(meta["fm"].get("description", name))}
                    if name == "approve":
                        fm["disable-model-invocation"] = True  # Portable explicit-only discovery; adapter still confirms user intent.
                    content = api["serialize"](fm, "\nSelect the harness and surface explicitly before proceeding; load `$BUILD_OS_HOME/build/runtime.md` and that adapter. Preserve the original invocation arguments. Native execution remains unverified; stop if required capabilities are unavailable.\n\n" + meta["body"])
                value = encoded(content.encode())
                if harness != "claude":
                    # Do not silently rely on an authored same-name global skill.
                    global_skill = Path.home() / ".agents/skills" / f"build-os-{name}" / "SKILL.md"
                    reuse_global = scope == "project" and global_skill.exists()
                    if reuse_global:
                        require_owned_global(api, global_skill, value, f"commands/{name}.md")
                        if codex:
                            policy = codex[0]["skills"].get(name)
                            if policy:
                                require_owned_global(api, global_skill.parent / "agents/openai.yaml", encoded(api["yaml"].dump(policy, **api["YAML_DUMP_KWARGS"]).encode()), "adapters/codex/entrypoints.json")
                                require_retirement(path.parent / "agents/openai.yaml", owned, "adapters/codex/entrypoints.json")
                    # A recorded project skill can disappear in this transaction,
                    # but restoring a previous file would leave a duplicate.
                    retiring = reuse_global and can_retire(path, owned, f"commands/{name}.md")
                    # Legacy/native paths or ancestor skills must not create a
                    # second discoverable name alongside this shared output.
                    directories = [d / ".agents/skills" for d in (Path.cwd(), *Path.cwd().parents)]
                    directories += [Path.home() / ".agents/skills"]
                    if codex:
                        directories += [Path.cwd() / ".codex/skills", api["codex_home"]() / "skills"]
                    if "pi" in targets:
                        directories += [Path.cwd() / ".pi/skills", api["resolved_path"]("PI_CODING_AGENT_DIR", Path.home() / ".pi/agent") / "skills"]
                    for directory in dict.fromkeys(directories):
                        other = directory / f"build-os-{name}" / "SKILL.md"
                        selected = ((other == global_skill and reuse_global)
                                    or (other == path and (not reuse_global or retiring)))
                        if other.exists() and not selected:
                            raise ValueError(f"duplicate skill discovery conflict: {other}; preserve and reconcile explicitly")
                    if reuse_global:
                        continue  # Only after the complete discovery scan.
                outputs[path] = (value, f"commands/{name}.md")
                if codex and harness != "claude" and name in codex[0]["skills"]:
                    policy = api["yaml"].dump(codex[0]["skills"][name], **api["YAML_DUMP_KWARGS"])
                    outputs[path.parent / "agents/openai.yaml"] = (encoded(policy.encode()), "adapters/codex/entrypoints.json")
        if codex:
            native_root = (Path.cwd() / ".codex" if scope == "project" else api["codex_home"]()) / "agents"
            existing = api["codex_agents_report"]()
            for agent in existing:
                if agent.get("error"):
                    raise ValueError(f"invalid native agent binding: {agent['path']}; preserve and reconcile explicitly")
            for role, binding in codex[0]["roles"].items():
                path = native_root / (binding["name"] + ".toml")
                instructions = codex[1].replace("{role}", role)
                # JSON strings are valid TOML basic strings, with ASCII escapes
                # avoided so non-ASCII source instructions retain valid TOML.
                content = "\n".join(f"{key} = {json.dumps(value, ensure_ascii=False)}" for key, value in {**binding, "developer_instructions": instructions}.items()) + "\n"
                value = encoded(content.encode())
                global_agent = api["codex_home"]() / "agents" / path.name
                duplicates = [a for a in existing if a.get("name") == binding["name"] and Path(a["path"]) != path]
                if scope == "project" and global_agent.exists() and len(duplicates) == 1 and Path(duplicates[0]["path"]) == global_agent:
                    require_owned_global(api, global_agent, value, "adapters/codex/role-instructions.md")
                    require_retirement(path, owned, "adapters/codex/role-instructions.md")
                    continue
                if duplicates:
                    raise ValueError(f"duplicate native agent name conflict: {duplicates[0]['path']}; preserve and reconcile explicitly")
                outputs[path] = (value, "adapters/codex/role-instructions.md")
    finally:
        api["resolve_model"].__globals__["HARNESS"] = original_harness
    return outputs, warning


def merge_settings(path, core, claude):
    if path.exists():
        data = json.loads(path.read_text())
    else:
        data = {}
    if not isinstance(data, dict):
        raise ValueError(f"invalid settings mapping: {path}")
    hooks = data.setdefault("hooks", {})
    worktree = data.setdefault("worktree", {})
    if not isinstance(hooks, dict) or not isinstance(worktree, dict):
        raise ValueError(f"invalid settings hooks/worktree: {path}")
    entries = hooks.setdefault("PreToolUse", [])
    if not isinstance(entries, list) or any(not isinstance(e, dict) or not isinstance(e.get("hooks", []), list) or any(not isinstance(h, dict) for h in e.get("hooks", [])) for e in entries):
        raise ValueError(f"invalid settings hook entries: {path}")
    for name, matcher in (("isolation-guard", "Edit|Write|MultiEdit|NotebookEdit"), ("plan-redirect", "EnterPlanMode"), ("worktree-guard", "Bash")):
        command = shlex.quote(str(core / f"build/hooks/{name}.sh"))
        legacy = str(claude / f"build/hooks/{name}.sh")
        found = False
        for entry in entries[:]:
            if entry.get("matcher") != matcher:
                continue
            retained = []
            for hook in entry.get("hooks", []):
                # Only the exact standard transport is ours to consolidate. A
                # basename, wrapper, custom options or different matcher is not.
                candidate = hook.get("command")
                try:
                    tokens = shlex.split(candidate) if isinstance(candidate, str) else []
                except ValueError:
                    tokens = []
                known_path = tokens in ([legacy], [str(core / f"build/hooks/{name}.sh")])
                standard = (set(entry) == {"matcher", "hooks"} and set(hook) == {"type", "command"}
                            and hook.get("type") == "command")
                if known_path and hook.get("type") == "command" and not standard:
                    raise ValueError(f"customized Build OS hook conflict: {path}; preserve options and reconcile {candidate} explicitly")
                if standard and known_path:
                    if not found:
                        retained.append({"type": "command", "command": command})
                        found = True
                else:
                    retained.append(hook)
            if entry.get("hooks") and not retained:
                entries.remove(entry)
            else:
                entry["hooks"] = retained
        if not found:
            entries.append({"matcher": matcher, "hooks": [{"type": "command", "command": command}]})
    if "baseRef" in worktree and worktree["baseRef"] != "head":
        raise ValueError(f"settings conflict: {path} worktree.baseRef differs from head")
    worktree["baseRef"] = "head"
    mode = path.stat().st_mode & 0o777 if path.exists() else 0o600
    return encoded((json.dumps(data, indent=2) + "\n").encode(), mode)


def execute(api, args, install=False):
    config = absolute(os.environ.get("BUILD_OS_CONFIG_HOME", Path.home() / ".config/build-os"))
    journal_home = config if install or args.scope == "global" else Path.cwd() / ".build"
    if args.action in {"recover", "rollback"}:
        return recover(journal_home, args.action == "rollback", args.dry_run)
    if (journal_home / "pending-transaction.json").exists():
        raise ValueError("interrupted transaction pending; run install.sh recover before another operation")
    source = absolute(args.source_root or api["repo_root"]())
    targets = list(dict.fromkeys((args.targets or api["HARNESS"]).split(",")))
    if not targets or any(t not in {"claude", "codex", "pi"} for t in targets):
        raise ValueError("targets must be a comma-separated selection of claude,codex,pi")
    api["repo_root"].__globals__["repo_root"] = lambda: source
    api["repo_root"] = lambda: source
    api["check_personal_conflicts"]()
    state_path = config / "installation.json" if install or args.scope == "global" else Path.cwd() / ".build/generated.json"
    legacy_path = args.legacy_manifest or os.environ.get("BUILD_OS_LEGACY_MANIFEST")
    legacy = load(Path(legacy_path), None) if legacy_path else None
    tx = Transaction(state_path, "pending", legacy)
    if args.action == "remove":
        tx.remove(list(tx.old["owned"]))
        return tx.commit(args.dry_run)
    # Resolve legacy config before moving compatibility paths. Validate even when absent.
    global_path = None
    if install and not (config / "config.yaml").exists():
        global_path = api["claude_home"]() / "build/config.yaml"
    files = source_files(source) if install else None
    outputs, warning = projection(api, targets, "global" if install else args.scope, global_path, files, tx.old["owned"])
    core = absolute(os.environ.get("BUILD_OS_HOME", Path.home() / ".local/share/build-os"))
    version = digest(files) if files is not None else digest({str(p): v[0] for p, v in outputs.items()})
    tx.version = version
    if install:
        tx.manage(core, {"kind": "link", "target": str(core.parent / ("." + core.name + "-snapshots") / version)}, "core snapshot")
    # Directory symlink migration must have a trusted recorded link baseline.
    command_root = api["global_commands_dir"]() if install or args.scope == "global" else api["project_commands_dir"]()
    if "claude" in targets and command_root.is_symlink():
        actual = read(command_root)
        if not tx.trusted(command_root, actual):
            raise ValueError(f"unowned legacy symlink conflict: {command_root}; trusted prior manifest required")
        tx.operation(command_root, {"kind": "directory"})
        # Preserve all non-workflow files from the link without taking ownership.
        for child in command_root.iterdir():
            if files is not None and f"commands/{child.name}" not in files:
                raise ValueError(f"untracked legacy command entry: {child}; preserve and reconcile explicitly before migration")
            if child.is_symlink() or not child.is_file():
                raise ValueError(f"unsupported legacy command entry: {child}")
            if child in outputs and not tx.trusted(child, read(child)):
                raise ValueError(f"legacy generated-file baseline conflict: {child}; trusted prior output digest required")
            key = str(child)
            tx.virtual[key] = {"kind": "absent"}
            if child not in outputs:
                tx.operation(child, read(child))
    for path, (content, origin) in outputs.items():
        tx.manage(path, content, origin)
    # Retire only previously owned projection paths in the selected scope.
    global_scope = install or args.scope == "global"
    shared_root = (Path.home() if global_scope else Path.cwd()) / ".agents/skills"
    native_root = (api["codex_home"]() if global_scope else Path.cwd() / ".codex") / "agents"
    for key, record in list(tx.old["owned"].items()):
        path = Path(key)
        selected = (("claude" in targets and path.parent == command_root)
                    or (any(t in targets for t in ("codex", "pi")) and ".agents/skills" in key and record["origin"].startswith("commands/"))
                    or ("codex" in targets and record["origin"] in {"adapters/codex/entrypoints.json", "adapters/codex/role-instructions.md"}))
        if selected and path not in outputs:
            if not ("claude" in targets and path.parent == command_root):
                origin = retirement_origin(path, shared_root, native_root)
                require_retirement(path, tx.old["owned"], origin)
            tx.remove([key])
    if install:
        claude = api["claude_home"]()
        build_children = sorted({Path(relative).parts[1] for relative in files
                                 if Path(relative).parts[0] == "build" and len(Path(relative).parts) > 1}
                                - {"config.yaml", "memory"})
        # Single authoritative personal store, with compatibility aliases.
        for filename, oldname in (("config.yaml", "config.yaml"), ("collaboration.md", "memory/collaboration.md")):
            neutral, old = config / filename, claude / "build" / oldname
            if neutral.exists() and old.exists() and neutral.read_bytes() != old.read_bytes():
                raise ValueError(f"conflicting personal files: {neutral} and {old}")
            if filename == "config.yaml":
                api["load_yaml_file"](old)
                api["load_yaml_file"](neutral)
            content = old.read_bytes() if old.exists() else (b"{}\n" if filename == "config.yaml" else input_text(files, "build/memory/collaboration.md.example").encode())
            mode = old.stat().st_mode & 0o777 if old.exists() else 0o600
            tx.missing(neutral, content, mode)
        if "claude" in targets:
            build = claude / "build"
            if build.is_symlink():
                if not tx.trusted(build, read(build)) and str(build) not in tx.old["owned"]:
                    raise ValueError(f"unowned legacy symlink conflict: {build}; trusted prior manifest required")
                # A compatibility tree has stable links to the active snapshot and preferences.
                compat = config / "compatibility"
                for child in build_children:
                    tx.manage(compat / child, {"kind": "link", "target": str(core / "build" / child)}, "compatibility")
                tx.manage(compat / "config.yaml", {"kind": "link", "target": str(config / "config.yaml")}, "preferences alias")
                tx.manage(compat / "memory/collaboration.md", {"kind": "link", "target": str(config / "collaboration.md")}, "preferences alias")
                tx.manage(build, {"kind": "link", "target": str(compat)}, "compatibility")
            else:
                # Preserve real legacy directories and their custom files.
                for child in build_children:
                    tx.manage(build / child, {"kind": "link", "target": str(core / "build" / child)}, "compatibility")
                for rel, target in (("config.yaml", "config.yaml"), ("memory/collaboration.md", "collaboration.md")):
                    path = build / rel
                    # Matching existing bytes can move only with trusted prior provenance.
                    tx.manage(path, {"kind": "link", "target": str(config / target)}, "preferences alias")
            guidance = claude / "CLAUDE.md"
            if not guidance.exists() and not guidance.is_symlink():
                tx.manage(guidance, encoded(b"# Build OS\n\nResolve BUILD_OS_HOME and read its build/AGENTS.md and build/runtime.md. Select the claude adapter explicitly. Preserve project AGENTS.md and authored guidance.\n"), "Claude bootstrap")
            settings = claude / "settings.json"
            merged = merge_settings(settings, core, claude)
            if str(settings) not in tx.old["owned"] and settings.exists():
                # Valid settings are an explicit merge input, not arbitrary adopted output.
                tx.operation(settings, merged)
                tx.state["owned"][str(settings)] = {"generated": merged, "digest": digest(merged), "origin": "settings merge", "sourceVersion": version, "previous": read(settings)}
            else:
                tx.manage(settings, merged, "settings merge")
        local_bin = absolute(os.environ.get("BUILD_OS_BIN_HOME", Path.home() / ".local/bin"))
        for name in ("build-config", "new-project", "build-boundary", "scratch-done"):
            if name == "scratch-done":
                # Adopt the hand-made helper only when its bytes are the known reference;
                # anything else falls through to the unowned-conflict stop in manage().
                existing = local_bin / name
                actual = read(existing)
                if (actual["kind"] == "file" and str(existing) not in tx.old["owned"]
                        and hashlib.sha256(base64.b64decode(actual["data"])).hexdigest() in HAND_MADE_SCRATCH_DONE):
                    tx.legacy["outputs"][str(existing)] = digest(actual)
            if name == "build-config":
                # Keep the validated installer interpreter for subsequent normal
                # CLI calls; the system python may lack PyYAML or tomllib.
                script = str(core / "bin" / name)
                launcher = ("#!/bin/sh\n"
                            'if [ -n "${BUILD_OS_PYTHON:-}" ]; then\n'
                            f'  exec "$BUILD_OS_PYTHON" {shlex.quote(script)} "$@"\n'
                            "fi\n"
                            f'exec {shlex.quote(sys.executable)} {shlex.quote(script)} "$@"\n')
                tx.manage(local_bin / name, encoded(launcher.encode(), 0o755), "CLI")
            else:
                tx.manage(local_bin / name, {"kind": "link", "target": str(core / "bin" / name)}, "CLI")
    if os.environ.get("BUILD_OS_INSTALL_FAIL_VALIDATION"):
        raise ValueError("injected staged validation failure")
    if install:
        stage_snapshot(source, core, files, args.dry_run)
    rc = tx.commit(args.dry_run)
    return 5 if warning else rc


def installer_main(argv=None):
    parser = argparse.ArgumentParser(description="Stage, validate and install selected Build OS targets.")
    parser.add_argument("action", nargs="?", choices=("install", "recover", "rollback", "remove"), default="install")
    parser.add_argument("--source-root")
    parser.add_argument("--targets", default="claude")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--legacy-manifest")
    args = parser.parse_args(argv)
    source = absolute(args.source_root or Path(__file__).resolve().parent.parent)
    api = runpy.run_path(str(source / "bin/build-config"), run_name="build_install_config")
    api["repo_root"].__globals__["LEGACY"] = False
    args.scope = "global"
    return execute(api, args, install=True)


if __name__ == "__main__":
    try:
        raise SystemExit(installer_main())
    except Exception as exc:
        print(f"error: {str(exc).splitlines()[0]}", file=__import__("sys").stderr)
        raise SystemExit(2)
