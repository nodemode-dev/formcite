import os
import secrets
import shutil
import sys
from pathlib import Path

from app.services import library
from app.services import transfer as svc
from app.services.transfer import ON_DUPLICATE
from app.store.errors import Invalid

CALLER_ENV = "FORMCITE_CALLER_DIR"


def _from_caller(path: str) -> str:
    return str(Path(os.environ.get(CALLER_ENV) or os.getcwd()) / Path(path).expanduser())


def _tag_counts(result: dict) -> str:
    return (f"{result['tags_created']} tags created, {result['tags_reused']} reused, "
            f"{result['items_tagged']} items tagged")


def _imported(result: dict, args) -> str:
    said = (
        f"Imported {len(result['added'])} items from {Path(args.file).name} as {result['format']} "
        f"(batch {result['batch_id']}); skipped {len(result['skipped'])} duplicates, {len(result['failed'])} failed."
    )
    return f"{said} Keywords as tags: {_tag_counts(result)}." if result.get("keywords_as_tags") else said


def _from_keywords_said(result: dict, args) -> str:
    if result["dry_run"]:
        return (f"Dry run over {result['items_checked']} items: would make {result['tags_created']} new tags, "
                f"reuse {result['tags_reused']}, tag {result['items_tagged']} items. Nothing changed.")
    return f"Checked {result['items_checked']} items: {_tag_counts(result)}."


def _write_out(target: Path, text: str) -> None:
    try:
        if target.exists() and not target.is_file():
            target.write_text(text, encoding="utf-8")
            return
        real = Path(os.path.realpath(target))
        staged = real.parent / f".formcite-{secrets.token_hex(8)}.tmp"
        try:
            with open(staged, "x", encoding="utf-8") as handle:
                handle.write(text)
                handle.flush()
                os.fsync(handle.fileno())
            if real.exists():
                shutil.copymode(real, staged)
            os.replace(staged, real)
        except BaseException:
            staged.unlink(missing_ok=True)
            raise
    except OSError as exc:
        raise Invalid(f"could not write {target}: {exc.strerror or exc}") from exc


def _export(args) -> dict:
    target = Path(_from_caller(args.out)) if args.out else None
    if target is not None and target.is_file() and not args.force:
        raise Invalid(f"{target} already exists; give --force to replace it")
    text = svc.run_export(args.ids or None, args.format, args.collection, args.tag)
    if target is not None:
        _write_out(target, text)
        return {"path": str(target), "format": args.format, "bytes": len(text.encode("utf-8"))}
    sys.stdout.write(text if text.endswith("\n") or not text else text + "\n")
    sys.stdout.flush()
    print(f"Exported as {args.format}.", file=sys.stderr)
    library.close_all()
    raise SystemExit(0)


def _formats_said(result: list[dict], args) -> str:
    ready = [f["name"] for f in result if f["available"]]
    return f"Formats available: {', '.join(ready) or 'none'}."


def register(sub) -> None:
    imp = sub.add_parser("import", help="import references from a BibTeX, RIS or CSL-JSON file")
    imp.add_argument("file")
    imp.add_argument("--format", metavar="NAME", help="format name (default: detect from the file)")
    imp.add_argument("--duplicates", choices=ON_DUPLICATE, default="skip", help="skip (default) or add items already in the library")
    imp.add_argument("--keywords-as-tags", action="store_true",
                     help="also add each entry's keywords as tags on the new item (off by default)")
    imp.set_defaults(
        run=lambda a: svc.run_import_file(_from_caller(a.file), a.format, a.duplicates, a.keywords_as_tags),
        say=_imported,
    )
    group = sub.add_parser("tags", help="convert keywords of items already in the library into tags")
    verbs = group.add_subparsers(dest="verb", required=True, metavar="VERB")
    fk = verbs.add_parser("from-keywords", help="add each item's keywords as tags")
    fk.add_argument("--collection", metavar="ID", help="only items in this collection")
    fk.add_argument("--dry-run", action="store_true", help="list the tags it would make with counts; change nothing")
    fk.set_defaults(run=lambda a: svc.run_tags_from_keywords(a.collection, a.dry_run), say=_from_keywords_said)
    exp = sub.add_parser("export", help="export items as BibTeX, RIS or CSL-JSON (default: the whole library as BibTeX)")
    exp.add_argument("--format", metavar="NAME", default="bibtex")
    exp.add_argument("--ids", nargs="+", metavar="ID")
    exp.add_argument("--collection", metavar="ID")
    exp.add_argument("--tag", metavar="NAME")
    exp.add_argument("--out", metavar="FILE", help="write to a file instead of stdout; a file already there is kept")
    exp.add_argument("--force", action="store_true", help="with --out, replace a file that is already there")
    exp.set_defaults(run=_export, say=lambda r, a: f"Exported as {r['format']} to {r['path']} ({r['bytes']} bytes).")
    sub.add_parser("formats", help="list import and export formats").set_defaults(
        run=lambda a: svc.format_list(), say=_formats_said)
