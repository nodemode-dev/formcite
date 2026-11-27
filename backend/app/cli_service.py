from app.cli_servicelog import _say as _log_say
from app.service import pairing, store, writelog


def _requests_say(result: dict, args) -> str:
    rows = result["requests"]
    lines = [f"{len(rows)} pairing requests waiting for you:"]
    lines.extend(f"  {r['id']}  {r['host']} ({r['name']})  asks to {r['scope']}  expires {r['expires_at']}" for r in rows)
    if rows:
        lines.append("Approve with ./formcite cli service approve ID, or deny with ./formcite cli service deny ID.")
    return "\n".join(lines)


def _tokens_say(result: dict, args) -> str:
    rows = result["tokens"]
    lines = [f"{len(rows)} service tokens:"]
    lines.extend(
        f"  {t['id']}  {t['host']} ({t['name']})  {t['scope']}  {'revoked' if t['revoked'] else 'active'}  last used {t['last_used_at'] or 'never'}"
        for t in rows
    )
    return "\n".join(lines)


def _decided_say(result: dict, args) -> str:
    if result["status"] == "approved":
        return f"Approved {result['id']} for {result['host']} ({result['name']}) to {result['scope']}. The host collects its token once."
    return f"Denied {result['id']} for {result['host']} ({result['name']})."


def _issued_say(result: dict, args) -> str:
    return f"Issued {result['id']} for {result['host']} ({result['name']}) to {result['scope']}. The token is printed once on stdout; keep it safe."


def _revoked_say(result: dict, args) -> str:
    return f"Revoked {result['id']} for {result['host']} ({result['name']}). It no longer answers."


def _scope(args) -> str | None:
    return "write" if args.write else "read" if args.read else None


def register(sub) -> None:
    group = sub.add_parser("service", help="approve apps and agents that ask for a FormCite service token, and manage tokens")
    verbs = group.add_subparsers(dest="verb", required=True, metavar="VERB")
    verbs.add_parser("requests", help="list pairing requests waiting for you").set_defaults(
        run=lambda a: {"requests": pairing.listing()}, say=_requests_say)
    approve = verbs.add_parser("approve", help="approve a pairing request")
    approve.add_argument("id")
    which = approve.add_mutually_exclusive_group()
    which.add_argument("--write", action="store_true", help="let the token read and write")
    which.add_argument("--read", action="store_true", help="let the token only read")
    approve.set_defaults(run=lambda a: pairing.approve(a.id, _scope(a)), say=_decided_say)
    deny = verbs.add_parser("deny", help="deny a pairing request")
    deny.add_argument("id")
    deny.set_defaults(run=lambda a: pairing.deny(a.id), say=_decided_say)
    verbs.add_parser("tokens", help="list service tokens").set_defaults(
        run=lambda a: {"tokens": store.tokens()}, say=_tokens_say)
    revoke = verbs.add_parser("revoke", help="revoke a service token")
    revoke.add_argument("id")
    revoke.set_defaults(run=lambda a: store.revoke(a.id), say=_revoked_say)
    issue = verbs.add_parser("issue", help="make a token directly for an app or agent you run yourself")
    issue.add_argument("host")
    issue.add_argument("--name", default=None, metavar="N")
    issue.add_argument("--write", action="store_true", help="let the token read and write")
    issue.set_defaults(run=lambda a: store.issue(a.host, a.name, "write" if a.write else "read"), say=_issued_say)
    log = verbs.add_parser("log", help="show the most recent writes made by apps and agents holding a token")
    log.add_argument("--limit", type=int, default=20, metavar="N")
    log.set_defaults(run=lambda a: writelog.recent(a.limit), say=_log_say)
