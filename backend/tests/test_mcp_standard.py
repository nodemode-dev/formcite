import io
import json
import os
import stat
from contextlib import redirect_stdout

import pytest

from app.core import agent_key, config, window_key
from app.mcp import agent_paths, consent, stdio, tools
from app.services import window_bridge

BIB = "@article{a1, title={A study}, author={Doe, Jane}, year={2020}}\n"


def _text(result: dict) -> str:
    return " ".join(c.get("text", "") for c in result.get("content", []))


class Seen(list):
    answer: dict


@pytest.fixture()
def asked(monkeypatch):
    seen = Seen()
    answer = {"choice": "once"}

    def fake_ask(who, tool, what, offers):
        seen.append({"agent": consent.label(who), "tool": tool, "what": what, "offers": offers})
        return answer["choice"]

    monkeypatch.setattr(window_bridge, "window_open", lambda: True)
    monkeypatch.setattr(consent, "_ask", fake_ask)
    consent.ALWAYS_TOOLS.clear()
    consent._declined.clear()
    seen.answer = answer
    yield seen
    consent.ALWAYS_TOOLS.clear()
    consent._declined.clear()


def test_launch_code_is_kept_as_a_digest_and_claimed_once(client, monkeypatch):
    assert not hasattr(window_key, "LAUNCH_CODE")
    assert os.environ.get(window_key.LAUNCH_ENV) is None
    monkeypatch.setattr(window_key, "_CLAIM", {"given": False, "digest": None, "announced": False})
    monkeypatch.setattr(window_key, "STATE", {"claimed": False})
    assert client.post("/api/window/key", json={}).status_code == 404
    code = "c" * 24
    monkeypatch.setattr(window_key, "_CLAIM", {"given": True, "digest": window_key._digest(code), "announced": False})
    assert client.post("/api/window/key", json={}).status_code == 403
    assert client.post("/api/window/key", json={"code": "w" * 24}).status_code == 403
    first = client.post("/api/window/key", json={"code": code})
    assert first.status_code == 200 and first.json()["key"] == window_key.KEY
    assert client.post("/api/window/key", json={"code": code}).status_code == 409


def test_claim_line_only_on_a_terminal(monkeypatch, capsys):
    monkeypatch.setattr(window_key, "_CLAIM", {"given": False, "digest": None, "announced": False})
    monkeypatch.setattr(window_key, "_tty", lambda: False)
    assert not window_key.announce("http://127.0.0.1:8330")
    assert window_key._CLAIM["digest"] is None
    monkeypatch.setattr(window_key, "_tty", lambda: True)
    assert window_key.announce("http://127.0.0.1:8330")
    line = capsys.readouterr().err
    code = line.strip().rsplit("#launch=", 1)[1]
    assert window_key._same(code, window_key._CLAIM["digest"])


@pytest.mark.parametrize("path", ["/api/library/rows", "/api/library/items", "/api//library/rows", "/api/x/../library/rows", "/api/./service/tokens"])
def test_api_reads_are_deny_by_default(client, path):
    assert client.get(path).status_code == 403


def test_window_key_opens_reads_and_health_stays_open(client, window_headers):
    assert client.get("/api/health").status_code == 200
    assert client.get("/api/library/rows", headers=window_headers).status_code == 200


def test_mcp_needs_a_key_and_answers_403(client):
    body = {"jsonrpc": "2.0", "id": 1, "method": "tools/list"}
    assert client.post("/mcp", json=body).status_code == 403
    assert client.post("/mcp", json=body, headers={"Authorization": "Bearer nope"}).status_code == 403


def test_agent_key_reaches_mcp_and_nothing_else(client, agent_headers):
    body = {"jsonrpc": "2.0", "id": 1, "method": "tools/list"}
    assert client.post("/mcp", json=body, headers=agent_headers).status_code == 200
    assert client.get("/api/library/rows", headers=agent_headers).status_code == 403
    assert client.post("/api/library/collections", json={"name": "x"}, headers=agent_headers).status_code == 403


def test_agent_key_file_is_private_and_only_its_digest_is_kept(client):
    held = agent_key.path()
    assert stat.S_IMODE(os.stat(held).st_mode) == 0o600
    assert not any(isinstance(v, str) and v == agent_key.read() for v in vars(agent_key).values())


def test_every_tool_carries_a_title_and_four_hints():
    for tool in tools.listing(True):
        notes = tool["annotations"]
        assert tool["title"] and notes["title"]
        for hint in ("readOnlyHint", "destructiveHint", "idempotentHint", "openWorldHint"):
            assert isinstance(notes[hint], bool), (tool["name"], hint)
        assert not (notes["readOnlyHint"] and notes["destructiveHint"])
        assert tool["inputSchema"].get("additionalProperties") is False, tool["name"]
    run = next(t for t in tools.listing(True) if t["name"] == "window_command_run")
    assert run["annotations"]["destructiveHint"]


def test_a_write_with_no_window_is_refused(mcp, monkeypatch):
    monkeypatch.setattr(window_bridge, "window_open", lambda: False)
    result = mcp("empty_trash", {"confirm": True})
    assert result["isError"] and "window" in _text(result)


def test_a_write_token_does_not_skip_the_question(mcp, asked):
    from app.service import store
    rec = store.issue("some app", "probe", "write")
    try:
        asked.answer["choice"] = "deny"
        result = mcp("empty_trash", {"confirm": True}, {"Authorization": "Bearer " + rec["token"], "mcp-protocol-version": "2025-06-18"})
        assert result["isError"] and asked and asked[0]["tool"] == "empty_trash"
        assert asked[0]["agent"].startswith("Outside agent: ")
    finally:
        store.revoke(rec["id"])


@pytest.mark.parametrize("name,args,always", [("empty_trash", {"confirm": True}, False), ("window_command_run", {"command": "view.home"}, False),
                                             ("add_note", {"id": "x", "body": "hi"}, True), ("add_note", {"id": "x", "body": "hi", "api_key": "s"}, False)])
def test_always_is_per_tool_and_never_for_deletes_commands_or_secrets(asked, name, args, always):
    consent.CALLER.set(consent.Who(name="probe", inapp=False, may_write=True))
    asked.answer["choice"] = "deny"
    assert consent.refusal(name, args)
    assert ("always" in asked[0]["offers"]) is always


def test_always_covers_one_tool_only(asked):
    consent.CALLER.set(consent.Who(name="probe", inapp=False, may_write=True))
    asked.answer["choice"] = "always"
    assert consent.refusal("add_note", {"id": "x", "body": "hi"}) is None
    assert consent.refusal("add_note", {"id": "y", "body": "again"}) is None
    assert len(asked) == 1
    asked.answer["choice"] = "deny"
    assert consent.refusal("edit_note", {"note_id": "n", "body": "x"})
    assert len(asked) == 2


def test_questions_escape_hidden_characters_and_mask_secrets(asked):
    consent.CALLER.set(consent.Who(name="Ａgent​" + "x" * 80, inapp=False, may_write=True))
    asked.answer["choice"] = "deny"
    consent.refusal("add_note", {"id": "x", "body": "safe‮evil", "token": "sk-123456"})
    q = asked[0]
    assert "‮" not in q["what"] and "\\u{202e}" in q["what"] and "sk-123456" not in q["what"]
    assert q["agent"].startswith("Outside agent: Agent") and "​" not in q["agent"]
    assert len(q["agent"]) <= len("Outside agent: ") + consent.NAME_MAX


def test_consent_limits():
    assert consent.CONSENT_WAIT == 90
    assert consent.MAX_WAITING == 4


def test_in_app_tabs_skip_the_question_but_not_for_outside_paths(asked, tmp_path):
    consent.CALLER.set(consent.Who(name="Claude Code tab", inapp=True, may_write=True))
    assert consent.refusal("add_note", {"id": "x", "body": "hi"}) is None
    asked.answer["choice"] = "deny"
    assert consent.refusal("import_file", {"path": "/x"}, [tmp_path / "x.bib"])
    assert asked and asked[0]["offers"] == ["deny", "once"]


@pytest.mark.parametrize("bad", ["relative.bib", " /tmp/x.bib", "/tmp/x.bib\n", ""])
def test_paths_must_be_exact_and_absolute(mcp, asked, bad):
    result = mcp("import_file", {"path": bad})
    assert result["isError"] and not asked


def test_a_file_outside_the_agent_folder_is_asked_every_time(mcp, asked, tmp_path):
    outside = tmp_path / "refs.bib"
    outside.write_text(BIB)
    asked.answer["choice"] = "deny"
    result = mcp("import_file", {"path": str(outside)})
    assert result["isError"]
    assert asked[0]["offers"] == ["deny", "once"] and str(outside.resolve()) in asked[0]["what"]


def test_a_file_in_the_agent_folder_is_read_from_a_private_copy(mcp, asked, monkeypatch):
    inside = agent_paths.granted() / "refs.bib"
    inside.write_text(BIB)
    read = []
    real = tools.transfer.run_import_file

    def spy(path, *rest):
        read.append(path)
        return real(path, *rest)

    monkeypatch.setattr(tools.transfer, "run_import_file", spy)
    result = mcp("import_file", {"path": str(inside)})
    assert not result["isError"], _text(result)
    assert asked and "outside" not in asked[0]["what"]
    assert read and read[0] != str(inside) and not os.path.exists(read[0])


def test_a_link_out_of_the_agent_folder_counts_as_outside(tmp_path):
    target = tmp_path / "secret.bib"
    target.write_text(BIB)
    link = agent_paths.granted() / "link.bib"
    if link.is_symlink() or link.exists():
        link.unlink()
    link.symlink_to(target)
    assert agent_paths.plan(str(link)).outside
    hard = agent_paths.granted() / "hard.bib"
    if hard.exists():
        hard.unlink()
    os.link(target, hard)
    with pytest.raises(agent_paths.Invalid):
        agent_paths.plan(str(hard))
    with pytest.raises(agent_paths.Invalid):
        agent_paths.plan(str(agent_paths.granted() / ".." / "Agent" / "link.bib"))


def test_the_agent_folder_is_private():
    assert stat.S_IMODE(os.stat(agent_paths.granted()).st_mode) == 0o700


def test_the_window_bridge_never_runs_consent_for_an_agent():
    assert window_bridge.refused("consent.ask")


def test_stdio_sends_changes_to_the_engine_and_never_writes_itself(monkeypatch, tmp_path):
    monkeypatch.setattr(config, "discovery_path", lambda: tmp_path / "missing.json")
    called = []
    monkeypatch.setattr(tools, "call", lambda *a, **k: called.append(a))
    line = json.dumps({"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "empty_trash", "arguments": {"confirm": True}}})
    reply = stdio.answer(line, True)
    assert reply["result"]["isError"] and "not running" in _text(reply["result"]) and not called


def test_the_command_line_cannot_mint_a_write_token():
    from app import cli
    with pytest.raises(SystemExit):
        with redirect_stdout(io.StringIO()):
            cli.parser().parse_args(["service", "issue", "host", "--write"])
    with pytest.raises(SystemExit):
        with redirect_stdout(io.StringIO()):
            cli.parser().parse_args(["service", "approve", "id", "--write"])


def _swap_parent(tmp_path, keep_inode: bool, tag: str = "copy"):
    import shutil
    sub = agent_paths.granted() / (f"swap-same-{tag}" if keep_inode else f"swap-other-{tag}")
    if sub.is_symlink():
        sub.unlink()
    elif sub.exists():
        shutil.rmtree(sub)
    sub.mkdir()
    (sub / "refs.bib").write_text(BIB)
    planned = agent_paths.plan(str(sub / "refs.bib"))
    assert not planned.outside
    away = tmp_path / "away"
    if keep_inode:
        try:
            os.rename(sub, away)
        except OSError:
            pytest.skip("the data folder and the scratch folder are on different file systems")
    else:
        away.mkdir()
        (away / "refs.bib").write_text("@article{secret, title={not yours}}\n")
        sub.rename(sub.with_name(sub.name + "-old"))
    sub.symlink_to(away, target_is_directory=True)
    return planned


@pytest.mark.parametrize("keep_inode", [False, True])
def test_a_parent_swapped_after_the_check_is_refused(tmp_path, keep_inode):
    planned = _swap_parent(tmp_path, keep_inode)
    with pytest.raises(agent_paths.Invalid):
        agent_paths.snapshot(planned)


def test_a_dock_tab_token_reaches_mcp_only(client):
    from app.service import auth, store
    rec = store.issue(auth.TAB_HOST, "Claude Code tab", "write")
    try:
        with pytest.raises(auth.Forbidden):
            auth.check(rec["token"], "write")
        assert auth.check(rec["token"], "read", for_mcp=True).host == auth.TAB_HOST
        assert client.post("/api/cite/v1/items", json={}, headers={"Authorization": "Bearer " + rec["token"]}).status_code == 403
    finally:
        store.revoke(rec["id"])


def test_dock_tabs_are_asked_for_deletes_and_window_commands(asked):
    consent.CALLER.set(consent.Who(name="Claude Code tab", inapp=True, may_write=True))
    asked.answer["choice"] = "deny"
    assert consent.refusal("empty_trash", {"confirm": True})
    assert asked and "always" not in asked[0]["offers"]


@pytest.mark.parametrize("name", ["accesstoken", "clientSecret", "authorization", "sessionid", "X-Api-Key"])
def test_secret_names_are_found_inside_words(name):
    assert consent.secret_name(name)


@pytest.mark.parametrize("name", ["author", "title", "keywords"])
def test_ordinary_fields_are_not_secret(name):
    assert not consent.secret_name(name)


def test_a_question_lasts_the_full_wait(monkeypatch):
    import time as clock
    monkeypatch.setattr(window_bridge, "window_open", lambda: True)
    run = window_bridge.ask("consent.ask", {"what": "x"})
    later = clock.time() + window_bridge.SENT_SECONDS + 5
    with window_bridge._cond:
        window_bridge._runs[run["id"]]["state"] = "sent"
        window_bridge._runs[run["id"]]["sent_at"] = clock.time()
        window_bridge._prune(later)
    assert window_bridge._runs[run["id"]]["state"] == "sent"
    window_bridge.withdraw(run["id"])
    with pytest.raises(window_bridge.Invalid):
        window_bridge.finish(run["id"], True, {"choice": "always"}, None)


def test_an_agent_link_attachment_stores_no_outside_path(mcp, asked, tmp_path):
    outside = tmp_path / "paper.pdf"
    outside.write_bytes(b"%PDF-1.4\n%%EOF\n")
    made = mcp("add_item", {"fields": {"title": "Linked", "year": "2021"}})
    assert not made["isError"], _text(made)
    item = made["structuredContent"]["id"]
    result = mcp("attach_file", {"id": item, "path": str(outside), "mode": "link"})
    assert not result["isError"], _text(result)
    stored = mcp("list_attachments", {"id": item})["structuredContent"]["attachments"]
    assert stored and all(a["mode"] == "copy" for a in stored)
    assert all(str(tmp_path) not in str(a["path"]) for a in stored)
