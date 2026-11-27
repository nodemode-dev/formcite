from app.services import duplicates as svc


def _listed(result: dict) -> str:
    lines = [f"{result['count']} groups of duplicates"]
    for n, group in enumerate(result["groups"], 1):
        lines.append(f"  group {n}: " + ", ".join(f"{g['id']} ({g['title']}, {g['year'] or 'no year'})" for g in group))
    return "\n".join(lines)


def _merged(result: dict) -> str:
    return (
        f"Kept item {result['kept']}; moved to the trash: {', '.join(result['trashed'])}. "
        f"Filled {len(result['filled'])} fields, moved {len(result['tags'])} tags, {len(result['collections'])} collections, "
        f"{len(result['notes'])} notes, {len(result['attachments'])} attachments, {len(result['relations'])} relations."
    )


def register(sub) -> None:
    group = sub.add_parser("duplicates", help="find and merge duplicate items")
    verbs = group.add_subparsers(dest="verb", required=True, metavar="VERB")
    verbs.add_parser("list", help="list every group of items that match each other").set_defaults(
        run=lambda a: svc.duplicates_list(), say=lambda r, a: _listed(r))
    merge = verbs.add_parser("merge", help="merge items into one kept item; the others go to the trash")
    merge.add_argument("keep", metavar="KEEP")
    merge.add_argument("others", nargs="+", metavar="OTHER")
    merge.set_defaults(run=lambda a: svc.duplicates_merge(a.keep, a.others), say=lambda r, a: _merged(r))
