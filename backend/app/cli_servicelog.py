from app.service import writelog


def _say(result: dict, args) -> str:
    lines = [f"{len(result['entries'])} writes by token holders, newest first, from {result['file']}"]
    for e in result["entries"]:
        ids = ", ".join(e.get("created") or []) or ", ".join(e.get("changed") or []) or "-"
        outcome = e["outcome"] if not e.get("error") else f"{e['outcome']}: {e['error']}"
        lines.append(f"  {e['time']}  {e['host']} ({e['name']}, {e['token_id']})  {e['route']}  {ids}  {outcome}")
    return "\n".join(lines)


def register(sub) -> None:
    p = sub.add_parser("service-log", help="show the most recent writes made by apps and agents holding a token")
    p.add_argument("--limit", type=int, default=20, metavar="N")
    p.set_defaults(run=lambda a: writelog.recent(a.limit), say=_say)
