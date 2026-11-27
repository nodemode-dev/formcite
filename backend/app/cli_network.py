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


def _contact_run(args) -> dict:
    if args.clear:
        return overview.set_contact(None)
    if args.address:
        return overview.set_contact(args.address)
    return overview.listing()


def _contact_say(result: dict, args) -> str:
    if result.get("contact"):
        return f"Contact address: {result['contact']}. It is sent only to services that ask callers to name one."
    return "No contact address is set, so none is sent."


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
    contact = verbs.add_parser("contact", help="set, show or clear the contact address sent to services that ask for one")
    contact.add_argument("address", nargs="?", default=None, help="an email address; leave out to show the current one")
    contact.add_argument("--clear", action="store_true", help="remove the contact address")
    contact.set_defaults(run=_contact_run, say=_contact_say)
    log = verbs.add_parser("log", help="show the most recent outbound calls")
    log.add_argument("--limit", type=int, default=20, metavar="N")
    log.set_defaults(run=lambda a: overview.log(a.limit), say=_log_say)
