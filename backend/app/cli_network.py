from app.net import overview


def _list_say(result: dict, args) -> str:
    if result["forced_offline"]:
        head = "The network is forced off by FORMCITE_OFFLINE=1."
    else:
        head = f"The network is {'on' if result['enabled'] else 'off'}."
    lines = [head, f"{len(result['services'])} services declared:"]
    lines.extend(
        f"  {s['name']:<16} {'on ' if s['enabled'] else 'off'}  {s['host']:<28} {s['purpose']}" for s in result["services"]
    )
    return "\n".join(lines)


def _log_say(result: dict, args) -> str:
    lines = [f"{len(result['entries'])} calls, newest first, from {result['file']}"]
    for e in result["entries"]:
        outcome = e.get("status") if e.get("error") is None else f"{e.get('status') or '-'} {e['error']}"
        lines.append(f"  {e['time']}  {e['service']}  {e['host']}{e['path']}  {outcome}  {e['ms']} ms")
    return "\n".join(lines)


def register(sub) -> None:
    group = sub.add_parser("network", help="see and switch the outbound services, and read the call log")
    verbs = group.add_subparsers(dest="verb", required=True, metavar="VERB")
    verbs.add_parser("list", help="list the declared services and their switches").set_defaults(
        run=lambda a: overview.listing(), say=_list_say)
    verbs.add_parser("on", help="turn the network on").set_defaults(
        run=lambda a: overview.set_network(True), say=_list_say)
    verbs.add_parser("off", help="turn the network off; nothing is fetched").set_defaults(
        run=lambda a: overview.set_network(False), say=_list_say)
    for verb, on, text in (("enable", True, "turn one service on"), ("disable", False, "turn one service off")):
        p = verbs.add_parser(verb, help=text)
        p.add_argument("name")
        p.set_defaults(run=lambda a, on=on: overview.set_service(a.name, on), say=_list_say)
    log = verbs.add_parser("log", help="show the most recent outbound calls")
    log.add_argument("--limit", type=int, default=20, metavar="N")
    log.set_defaults(run=lambda a: overview.log(a.limit), say=_log_say)
