#!/usr/bin/env python3
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "backend"))
import engine_start  # noqa: E402
from app.services import agent_lookup  # noqa: E402

SOURCE = os.path.join(ROOT, ".claude", "skills")
SKIP_DIRS = {"__pycache__", "node_modules", ".git"}
SKIP_FILES = {".DS_Store"}
LAUNCHER = "formcite"
USE_SKILLS = ("formcite",)
CLIENTS = ("claude", "codex", "cursor", "antigravity", "opencode")
LAUNCH = os.path.join(ROOT, LAUNCHER)
if os.name == "nt":
    LAUNCH = os.path.join(ROOT, LAUNCHER + ".bat")
MANIFEST = Path(ROOT, "agents", "manifest.json")
DOCK = {
    "present": True,
    "positions": ["bottom", "right"],
    "tabs": ["shell", "claude", "codex", "opencode", "grok", "cursor", "antigravity", "ollama"],
}


def server_args(write):
    return ["run", "mcp", "--allow-write"] if write else ["run", "mcp"]


def runs_mcp(words):
    return words[:1] == ["mcp"] or words[:2] == ["run", "mcp"]


def files_under(base):
    found = {}
    if not os.path.isdir(base):
        return found
    for folder, dirs, names in os.walk(base):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(names):
            if name in SKIP_FILES or name.endswith(".pyc"):
                continue
            full = os.path.join(folder, name)
            found[os.path.relpath(full, base).replace(os.sep, "/")] = full
    return found


def read_bytes(path):
    with open(path, "rb") as f:
        return f.read()


def ours(entry):
    args = entry.get("args") if isinstance(entry, dict) else None
    return isinstance(args, list) and runs_mcp(args) and Path(str(entry.get("command", ""))).name == Path(LAUNCH).name


def backup(path, dry):
    if path.exists() and not dry:
        stamp = time.strftime('%Y%m%d-%H%M%S')
        kept = path.with_name(path.name + f".bak-{stamp}")
        count = 1
        while kept.exists():
            count += 1
            kept = path.with_name(path.name + f".bak-{stamp}-{count}")
        shutil.copy2(path, kept)
        return kept
    return None


def copy_skills(root, dry, said):
    for name in USE_SKILLS:
        source = Path(SOURCE) / name
        to = root / name
        if to.exists() and files_under(str(to)).keys() == files_under(str(source)).keys() and all(
                read_bytes(p) == read_bytes(str(to / rel)) for rel, p in files_under(str(source)).items()):
            said.append(f"  skill already at {to}")
            continue
        said.append(f"  skill -> {to}")
        if not dry:
            shutil.rmtree(to, ignore_errors=True)
            to.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(source, to)


def claude_bin():
    return os.environ.get("FORMCITE_CLAUDE_BIN") or shutil.which("claude")


def run_claude(words, env, capture=False):
    argv = agent_lookup.start_argv(words, env) if agent_lookup.windows() else words
    return subprocess.run(argv, env=env, capture_output=capture, text=True, timeout=60)


def install_claude(home, dry, write, said):
    said.append("Claude Code:")
    args = server_args(write)
    line = subprocess.list2cmdline([LAUNCH, *args])
    claude = claude_bin()
    if claude:
        env = dict(os.environ, HOME=str(home))
        have = run_claude([claude, "mcp", "get", LAUNCHER], env, capture=True)
        if have.returncode == 0 and LAUNCH in have.stdout:
            said.append(f"  MCP server {LAUNCHER} already set (user scope)")
        elif have.returncode == 0:
            said.append(f"  Claude Code has a server named {LAUNCHER} that FormCite did not write; left alone")
        else:
            said.append(f"  claude mcp add --scope user {LAUNCHER} -- {line}")
            if not dry:
                run_claude([claude, "mcp", "add", "--scope", "user", LAUNCHER, "--", LAUNCH, *args], env).check_returncode()
    else:
        said.append(f"  the claude command was not found; once it runs: claude mcp add --scope user {LAUNCHER} -- {line}")
    copy_skills(home / ".claude" / "skills", dry, said)


def codex_config(home):
    return Path(os.environ.get("CODEX_HOME", home / ".codex")) / "config.toml"


def codex_block(text):
    return re.search(rf"(?ms)^\[mcp_servers\.{LAUNCHER}\]\n.*?(?=^\[|\Z)", text)


def install_codex(home, dry, write, said):
    said.append("Codex:")
    cfg = codex_config(home)
    args = server_args(write)
    block = f'[mcp_servers.{LAUNCHER}]\ncommand = {json.dumps(LAUNCH, ensure_ascii=False)}\nargs = {json.dumps(args, ensure_ascii=False)}\nstartup_timeout_sec = 90\ntool_timeout_sec = 600\n'
    text = cfg.read_text(encoding="utf-8") if cfg.exists() else ""
    found = codex_block(text)
    if found and found.group(0).strip() == block.strip():
        said.append(f"  MCP server {LAUNCHER} already in {cfg}")
    elif found and json.dumps(LAUNCH, ensure_ascii=False) not in found.group(0):
        said.append(f"  {cfg} has a server named {LAUNCHER} that FormCite did not write; left alone")
    else:
        said.append(f"  MCP server {LAUNCHER} -> {cfg} (args {args})")
        if not dry:
            kept = backup(cfg, dry)
            if kept:
                said.append(f"  backup {kept}")
            cfg.parent.mkdir(parents=True, exist_ok=True)
            new = text[:found.start()] + block + "\n" + text[found.end():] if found else (text.rstrip("\n") + "\n\n" if text.strip() else "") + block
            cfg.write_text(new, encoding="utf-8")
    copy_skills(home / ".agents" / "skills", dry, said)


def install_json(label, cfg, dry, write, said):
    try:
        data = json.loads(cfg.read_text(encoding="utf-8") or "{}") if cfg.exists() else {}
    except ValueError:
        data = None
    if not isinstance(data, dict) or not isinstance(data.get("mcpServers", {}), dict):
        said.append(f"  {cfg} is not an MCP servers file FormCite can read; left alone")
        return
    entry = {"command": LAUNCH, "args": server_args(write)}
    have = data.get("mcpServers", {}).get(LAUNCHER)
    if have == entry:
        said.append(f"  MCP server {LAUNCHER} already in {cfg}")
    elif have is not None and not ours(have):
        said.append(f"  {cfg} has a server named {LAUNCHER} that FormCite did not write; left alone")
    else:
        said.append(f"  MCP server {LAUNCHER} -> {cfg} (args {entry['args']})")
        if not dry:
            kept = backup(cfg, dry)
            if kept:
                said.append(f"  backup {kept}")
            data.setdefault("mcpServers", {})[LAUNCHER] = entry
            cfg.parent.mkdir(parents=True, exist_ok=True)
            part = cfg.with_name(cfg.name + f".part-{os.getpid()}")
            part.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
            os.replace(part, cfg)


def install_cursor(home, dry, write, said):
    said.append("Cursor:")
    install_json("Cursor", home / ".cursor" / "mcp.json", dry, write, said)
    copy_skills(home / ".agents" / "skills", dry, said)


def install_antigravity(home, dry, write, said):
    said.append("Antigravity:")
    cfg = home / ".gemini" / "config" / "mcp_config.json"
    older = home / ".gemini" / "antigravity-cli" / "mcp_config.json"
    if older.exists() and not cfg.exists():
        said.append(f"  an older file was seen at {older} and left alone; the documented file is {cfg}")
    install_json("Antigravity", cfg, dry, write, said)


def opencode_config(home):
    return Path(os.environ.get("XDG_CONFIG_HOME", home / ".config")) / "opencode" / "opencode.json"


def opencode_entry(write):
    return {"type": "local", "command": [LAUNCH, *server_args(write)]}


def ours_opencode(entry):
    command = entry.get("command") if isinstance(entry, dict) else None
    return isinstance(command, list) and len(command) > 1 and runs_mcp(command[1:]) and Path(str(command[0])).name == Path(LAUNCH).name


def install_opencode(home, dry, write, said):
    said.append("OpenCode:")
    cfg = opencode_config(home)
    try:
        data = json.loads(cfg.read_text(encoding="utf-8") or "{}") if cfg.exists() else {}
    except ValueError:
        data = None
    servers = data.get("mcp", {}).get("servers", {}) if isinstance(data, dict) and isinstance(data.get("mcp", {}), dict) else None
    if not isinstance(servers, dict):
        said.append(f"  {cfg} is not an OpenCode config FormCite can read; left alone")
        return
    entry = opencode_entry(write)
    have = servers.get(LAUNCHER)
    if have == entry:
        said.append(f"  MCP server {LAUNCHER} already in {cfg}")
    elif have is not None and not ours_opencode(have):
        said.append(f"  {cfg} has a server named {LAUNCHER} that FormCite did not write; left alone")
    else:
        said.append(f"  MCP server {LAUNCHER} -> {cfg} (command {entry['command'][1:]})")
        if not dry:
            kept = backup(cfg, dry)
            if kept:
                said.append(f"  backup {kept}")
            data.setdefault("$schema", "https://opencode.ai/config.json")
            data.setdefault("mcp", {}).setdefault("servers", {})[LAUNCHER] = entry
            cfg.parent.mkdir(parents=True, exist_ok=True)
            part = cfg.with_name(cfg.name + f".part-{os.getpid()}")
            part.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
            os.replace(part, cfg)
    copy_skills(home / ".agents" / "skills", dry, said)


def launch_line():
    try:
        bins = json.loads(Path(ROOT, "src-tauri", "tauri.conf.json").read_text(encoding="utf-8"))["bundle"]["externalBin"]
        entry = Path(ROOT, "backend", "formcite_engine.py").read_text(encoding="utf-8")
    except (OSError, ValueError, KeyError):
        return None
    engine = next((Path(b).name for b in bins if Path(b).name.endswith("-engine")), None)
    answers = re.search(r"if engine_start\.prepare\(\):\n\s+return mcp\(\)", entry)
    return {"binary": engine, "args": list(engine_start.MCP_WORDS[0])} if engine and answers else None


def skill_entries():
    found = []
    for folder in sorted(p for p in Path(SOURCE).iterdir() if (p / "SKILL.md").is_file()):
        subs = folder / "sub-skills"
        names = sorted(p.name for p in subs.iterdir() if (p / "SUB-SKILL.md").is_file()) if subs.is_dir() else []
        found.append({"name": folder.name, "sub_skills": names})
    return found


def manifest_text():
    from app.mcp import tools

    launch = launch_line()
    listed = tools.listing(False)
    body = {
        "format": "form-agent-manifest",
        "version": 1,
        "app": LAUNCHER,
        "mcp": {
            "tools": [t["name"] for t in listed],
            "read_only": [t["name"] for t in listed if t["annotations"].get("readOnlyHint")],
            "approval_gated": [],
            "transports": ["stdio", "http"],
            **({"launch": launch} if launch else {}),
        },
        "skills": skill_entries(),
        "dock": DOCK,
        "extensions": None,
    }
    return json.dumps(body, indent=2) + "\n"


def sync(only_check):
    wanted = manifest_text()
    have = MANIFEST.read_text(encoding="utf-8") if MANIFEST.is_file() else ""
    if have == wanted:
        print("agents: in step")
        return 0
    if only_check:
        print("agents: agents/manifest.json is out of step (run ./formcite agents sync)")
        return 1
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(wanted, encoding="utf-8")
    print("agents: updated agents/manifest.json")
    return 0


def home_dir():
    return Path(os.environ.get("HOME", str(Path.home())))


def install(clients, dry, write):
    home = home_dir()
    said = []
    steps = {"claude": install_claude, "codex": install_codex, "cursor": install_cursor, "antigravity": install_antigravity, "opencode": install_opencode}
    for client in clients or CLIENTS:
        steps[client](home, dry, write, said)
    print(("Would do (dry run):\n" if dry else "") + "\n".join(said))
    if not dry:
        mode = "with write tools (--allow-write)" if write else "read-only"
        print(f"\nThe server is registered {mode}. Restart the clients to pick it up.")
    return 0


def describe(entry):
    if entry is None:
        return "not registered"
    if not ours(entry):
        return "a server named formcite that FormCite did not write"
    return "registered, " + ("write-enabled" if "--allow-write" in entry.get("args", []) else "read-only")


def check():
    home = home_dir()
    lines = []
    claude = claude_bin()
    if claude:
        have = run_claude([claude, "mcp", "get", LAUNCHER], dict(os.environ, HOME=str(home)), capture=True)
        lines.append(f"Claude Code: {'registered' if have.returncode == 0 else 'not registered'} (claude mcp get {LAUNCHER})")
    else:
        lines.append("Claude Code: the claude command was not found, so its list cannot be read")
    cfg = codex_config(home)
    text = cfg.read_text(encoding="utf-8") if cfg.exists() else ""
    found = codex_block(text)
    state = "not registered"
    if found:
        state = "registered, " + ("write-enabled" if "--allow-write" in found.group(0) else "read-only") if json.dumps(LAUNCH, ensure_ascii=False) in found.group(0) else "a server named formcite that FormCite did not write"
    lines.append(f"Codex: {state} ({cfg})")
    for label, path in (("Cursor", home / ".cursor" / "mcp.json"), ("Antigravity", home / ".gemini" / "config" / "mcp_config.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8") or "{}") if path.exists() else {}
            entry = (data.get("mcpServers") or {}).get(LAUNCHER)
            lines.append(f"{label}: {describe(entry)} ({path})")
        except (ValueError, AttributeError):
            lines.append(f"{label}: {path} is not JSON FormCite can read")
    cfg = opencode_config(home)
    try:
        entry = ((json.loads(cfg.read_text(encoding="utf-8") or "{}") if cfg.exists() else {}).get("mcp") or {}).get("servers", {}).get(LAUNCHER)
        state = "not registered" if entry is None else "a server named formcite that FormCite did not write" if not ours_opencode(entry) else \
            "registered, " + ("write-enabled" if "--allow-write" in entry["command"] else "read-only")
        lines.append(f"OpenCode: {state} ({cfg})")
    except (ValueError, AttributeError):
        lines.append(f"OpenCode: {cfg} is not JSON FormCite can read")
    for name in USE_SKILLS:
        for root in (home / ".claude" / "skills", home / ".agents" / "skills"):
            lines.append(f"skill {name}: {'present' if (root / name / 'SKILL.md').is_file() else 'absent'} ({root / name})")
    print("\n".join(lines))
    return 0


def main():
    parser = argparse.ArgumentParser(prog=f"{LAUNCHER} agents", description="register FormCite's MCP server and skill with agent clients")
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("check", help="report what is registered for this user")
    inst = sub.add_parser("install", help="register FormCite's MCP server with Claude Code, Codex, Cursor, Antigravity and OpenCode for this user, and its skill with all but Antigravity")
    inst.add_argument("clients", nargs="*", choices=list(CLIENTS), help="which clients (default all five)")
    inst.add_argument("--dry-run", action="store_true", help="say what would change and change nothing")
    inst.add_argument("--allow-write", action="store_true", help="register the server with its write tools on (./formcite run mcp --allow-write)")
    step = sub.add_parser("sync", help="write agents/manifest.json, what FormCite offers agents, from the code")
    step.add_argument("--check", action="store_true", help="change nothing, and stop with 1 when the file is out of step")
    args = parser.parse_args()
    if args.action == "sync":
        return sync(args.check)
    if args.action == "install":
        return install(args.clients, args.dry_run, args.allow_write)
    return check()


if __name__ == "__main__":
    sys.exit(main())
