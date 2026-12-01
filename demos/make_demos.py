import json
import os
import random
import shutil
import sqlite3
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEMOS = ROOT / "demos"
STARTERS = ROOT / "templates" / "starters"

GIVEN = ["Ada", "Bram", "Celia", "Dario", "Edda", "Femi", "Greta", "Hugo", "Ines", "Jonas", "Kaia", "Luca", "Mina", "Nils",
         "Orla", "Pavel", "Quinn", "Rosa", "Soren", "Tala", "Uma", "Viktor", "Wren", "Ximena", "Yusuf", "Zora", "Amara",
         "Bastian", "Chiara", "Desmond", "Elif", "Farid", "Hanne", "Ikaika", "Juno", "Kenji", "Leonie", "Marisol", "Noor",
         "Otto", "Priya", "Rafael", "Saoirse", "Tobias", "Vesna", "Wilhelmina", "Yara", "Aurelio", "Beatrix", "Cosmo"]
FAMILY = ["Ashgrove", "Brightwater", "Calloway", "Delacourt", "Ellery", "Fenwright", "Galloway", "Harwood", "Ivesdale",
          "Jessamy", "Kettering", "Lindqvist", "Marrowfield", "Northcote", "Oakhurst", "Pellham", "Quarrington", "Rowntree",
          "Stavely", "Thornbury", "Underhill", "Vantongeren", "Whitlock", "Yardley", "Zeller", "Abernathy", "Bellweather",
          "Cardenas-Holt", "Dunmore", "Esterhazy-Lowe", "Fairbairn", "Gilchrist", "Halloran", "Ishikawa-Reed", "Juniper",
          "Kowalczyk", "Larkspur", "Montaigne-Blake", "Nakashima", "Okonkwo-Hart", "Pemberton", "Ravensworth", "Sandoval",
          "Tremaine", "Ulvaeus", "Varga", "Wexford", "Yilmaz-Grant", "Zabala", "Achterberg"]
PLACES = ["Harrowgate", "Port Ellery", "Calder Bay", "Brindlemoor", "Westmarch", "Lowen", "Saltford", "Ostrava Vale"]
PRESSES = ["Brindlemoor University Press", "Calder Bay Academic", "Harrowgate & Lowe", "Westmarch Scholarly",
           "Saltford House", "Lantern Field Books"]

URBAN = {
    "id": "urban-heat",
    "name": "Cooling the city: a thesis on urban heat",
    "library": "Demo - Urban heat thesis",
    "description": "A doctoral thesis library on urban heat islands: 260 references in collections by chapter, with tags, notes and a methods shelf.",
    "count": 260,
    "seed": 11,
    "journals": ["Journal of Urban Thermal Studies", "Cities and Climate Review", "Applied Urban Meteorology",
                 "Heat and Health Quarterly", "Landscape and Microclimate", "Remote Sensing of Built Environments"],
    "subjects": ["the surface urban heat island", "tree canopy cover", "cool roofs", "street canyon geometry",
                 "nocturnal heat retention", "heatwave mortality", "green roofs", "pavement albedo", "blue spaces",
                 "outdoor thermal comfort", "land surface temperature", "air temperature networks", "shade equity",
                 "anthropogenic heat", "heat action plans"],
    "places": ["a mid-latitude port city", "three coastal cities", "a dense inner suburb", "twelve European capitals",
               "a semi-arid metropolis", "informal settlements", "a river delta city", "a northern industrial town"],
    "verbs": ["Mapping", "Measuring", "Modelling", "Reducing", "Explaining", "Comparing", "Forecasting", "Monitoring"],
    "tags": ["remote sensing", "field campaign", "tree canopy", "cool roofs", "heatwave", "mortality", "albedo",
             "modelling", "policy", "equity", "green infrastructure", "air temperature", "review", "dataset"],
    "collections": [
        ("Thesis", None, []),
        ("1 Introduction", "Thesis", ["review", "policy"]),
        ("2 Measuring heat", "Thesis", ["remote sensing", "air temperature", "field campaign"]),
        ("3 Green and blue infrastructure", "Thesis", ["tree canopy", "green infrastructure"]),
        ("4 Materials and roofs", "Thesis", ["cool roofs", "albedo"]),
        ("5 Heat and health", "Thesis", ["heatwave", "mortality"]),
        ("6 Policy and equity", "Thesis", ["policy", "equity"]),
        ("Methods shelf", None, ["modelling", "dataset"]),
        ("To read", None, []),
    ],
    "notes": ["Key source for the chapter's framing; quote the definition on the first page.",
              "Their sensor siting differs from mine: check the height above ground before comparing.",
              "Good figure of the diurnal cycle; ask for permission before reusing it.",
              "Sample is small. Use as supporting evidence only.",
              "Supervisor recommended this one at the March meeting.",
              "Compare their albedo values with the ones in the materials chapter.",
              "Method could be repeated with my own temperature network.",
              "Cited in the review, but the conclusion is stronger than the data allow."],
}

HISTORY = {
    "id": "history-reading",
    "name": "Writing the past: a history reading list",
    "library": "Demo - History reading list",
    "description": "A seminar reading list on how history has been written: classic public-domain histories and 200 invented modern studies, by week and theme, with tags and notes.",
    "count": 200,
    "seed": 23,
    "journals": ["Historiography Review", "Journal of Archival Practice", "Past and Narrative",
                 "Studies in Early Modern Memory", "Chronicle and Method"],
    "subjects": ["the medieval chronicle", "Enlightenment historiography", "the archive", "national histories",
                 "oral testimony", "the Renaissance city", "revolutionary memory", "imperial record keeping",
                 "microhistory", "the history of reading", "maps and borders", "the printing press",
                 "monastic libraries", "the grand narrative", "local history societies"],
    "places": ["early modern Europe", "the Atlantic world", "the Mediterranean", "nineteenth-century Britain",
               "the Low Countries", "Renaissance Italy", "colonial port towns", "the Baltic"],
    "verbs": ["Reading", "Rethinking", "Recovering", "Narrating", "Questioning", "Tracing", "Remembering", "Ordering"],
    "tags": ["primary source", "historiography", "translation", "method", "archive", "memory", "empire",
             "revolution", "renaissance", "seminar", "essay question"],
    "collections": [
        ("Seminar weeks", None, []),
        ("Week 1 Ancient historians", "Seminar weeks", ["translation"]),
        ("Week 2 Chronicles and monks", "Seminar weeks", ["archive"]),
        ("Week 3 Renaissance and humanism", "Seminar weeks", ["renaissance"]),
        ("Week 4 Enlightenment histories", "Seminar weeks", ["historiography"]),
        ("Week 5 Revolutions", "Seminar weeks", ["revolution"]),
        ("Week 6 Empire and record", "Seminar weeks", ["empire"]),
        ("Week 7 Memory and testimony", "Seminar weeks", ["memory"]),
        ("Method and theory", None, ["method"]),
        ("Essay sources", None, ["essay question"]),
    ],
    "classics": [
        ("book", "The History of the Decline and Fall of the Roman Empire", [("Gibbon", "Edward")], "1776", "London", "Strahan and Cadell", ["primary source", "historiography"], "Week 4 Enlightenment histories"),
        ("book", "The History of England from the Accession of James the Second", [("Macaulay", "Thomas Babington")], "1848", "London", "Longman, Brown, Green, and Longmans", ["historiography"], "Week 4 Enlightenment histories"),
        ("book", "The Civilization of the Renaissance in Italy", [("Burckhardt", "Jacob")], "1878", "London", "C. Kegan Paul", ["renaissance", "translation"], "Week 3 Renaissance and humanism"),
        ("book", "The French Revolution: A History", [("Carlyle", "Thomas")], "1837", "London", "James Fraser", ["revolution", "primary source"], "Week 5 Revolutions"),
        ("book", "The Old Regime and the Revolution", [("Tocqueville", "Alexis de")], "1856", "London", "John Murray", ["revolution", "translation"], "Week 5 Revolutions"),
        ("book", "History of the Conquest of Mexico", [("Prescott", "William H.")], "1843", "New York", "Harper and Brothers", ["empire"], "Week 6 Empire and record"),
        ("book", "The Rise of the Dutch Republic", [("Motley", "John Lothrop")], "1856", "New York", "Harper and Brothers", ["historiography"], "Week 6 Empire and record"),
        ("book", "Ecclesiastical History of the English People", [("Bede", "")], "731", "", "", ["primary source", "archive"], "Week 2 Chronicles and monks"),
        ("book", "The Histories", [("Herodotus", "")], "-430", "", "", ["primary source", "translation"], "Week 1 Ancient historians"),
        ("book", "History of the Peloponnesian War", [("Thucydides", "")], "-400", "", "", ["primary source", "translation"], "Week 1 Ancient historians"),
        ("book", "The Annals", [("Tacitus", "")], "116", "", "", ["primary source", "translation"], "Week 1 Ancient historians"),
        ("book", "Chronicles", [("Froissart", "Jean")], "1400", "", "", ["primary source", "archive"], "Week 2 Chronicles and monks"),
        ("book", "The Prince", [("Machiavelli", "Niccolo")], "1532", "", "", ["renaissance", "primary source"], "Week 3 Renaissance and humanism"),
        ("book", "Montcalm and Wolfe", [("Parkman", "Francis")], "1884", "Boston", "Little, Brown, and Company", ["empire"], "Week 6 Empire and record"),
        ("book", "The Expansion of England", [("Seeley", "John Robert")], "1883", "London", "Macmillan", ["empire", "historiography"], "Week 6 Empire and record"),
    ],
    "notes": ["Read the preface first: it states the author's method in two pages.",
              "Set text for the essay on narrative and evidence.",
              "Compare the translation's wording with the older one in the library.",
              "Seminar question: whose voices are missing from this archive?",
              "Strong on sources, weak on context. Good for the method week.",
              "Bring a passage to week 5 for close reading.",
              "The appendix lists the manuscripts used; useful for the essay.",
              "Disagrees with the classic account; pair the two in discussion."],
}

LAB = {
    "id": "lab-methods",
    "name": "Bench to paper: a cell biology lab's methods library",
    "library": "Demo - Lab methods",
    "description": "A shared library for a cell biology lab: 240 methods papers, protocols and datasets by technique, with a journal club shelf, tags and notes.",
    "count": 240,
    "seed": 37,
    "journals": ["Journal of Cell Methods", "Quantitative Cell Imaging", "Bench Protocols Letters",
                 "Cytometry and Sorting", "Genome Editing Practice", "Statistics for the Life Sciences"],
    "subjects": ["live-cell imaging", "CRISPR knock-in efficiency", "flow cytometry panels", "organoid culture",
                 "single-cell sequencing", "western blot quantification", "confocal deconvolution",
                 "fluorescent reporters", "mitochondrial staining", "image segmentation", "replicate design",
                 "antibody validation", "lentiviral transduction", "spheroid invasion assays", "phototoxicity"],
    "places": ["human fibroblasts", "intestinal organoids", "zebrafish embryos", "HeLa cells", "primary neurons",
               "yeast", "mouse embryonic stem cells", "patient-derived cells"],
    "verbs": ["Improving", "Benchmarking", "Optimising", "Validating", "Automating", "Quantifying", "Standardising", "Scaling"],
    "tags": ["microscopy", "crispr", "flow cytometry", "statistics", "protocol", "dataset", "software",
             "antibodies", "organoids", "sequencing", "journal club", "reagent"],
    "collections": [
        ("Techniques", None, []),
        ("Microscopy", "Techniques", ["microscopy"]),
        ("Genome editing", "Techniques", ["crispr"]),
        ("Flow cytometry", "Techniques", ["flow cytometry"]),
        ("Culture and organoids", "Techniques", ["organoids"]),
        ("Sequencing", "Techniques", ["sequencing"]),
        ("Statistics and analysis", None, ["statistics", "software"]),
        ("Lab protocols", None, ["protocol", "reagent"]),
        ("Journal club 2026", None, ["journal club"]),
    ],
    "notes": ["We use the modified version of step 4 (30 min instead of 15). See the lab protocol folder.",
              "Antibody lot matters: order the same catalogue number as in the methods.",
              "Presented at journal club; slides in the shared drive.",
              "Power analysis in the supplement is worth copying for our grant.",
              "Their segmentation code is open; try it on the March images.",
              "Phototoxicity controls missing. Do not cite as a reference method.",
              "Check the replicate numbers before quoting the effect size.",
              "Good starting point for the new student."],
}

STARTER_SETS = [
    ("thesis", "Thesis or dissertation", "Collections for a thesis by chapter, with front matter, methods, data and a to-read shelf.",
     [("Thesis", None), ("Introduction", "Thesis"), ("Literature review", "Thesis"), ("Methods", "Thesis"), ("Results", "Thesis"), ("Discussion", "Thesis"), ("Conclusion", "Thesis"), ("Data and software", None), ("To read", None), ("Cited", None)],
     ["to read", "read", "cited", "key source", "method", "dataset", "quote"]),
    ("grant", "Grant proposal", "Collections for a research grant: case for support, prior work, methods, impact and the team's own papers.",
     [("Proposal", None), ("Case for support", "Proposal"), ("State of the art", "Proposal"), ("Methods and work plan", "Proposal"), ("Impact", "Proposal"), ("Team publications", None), ("Funder guidance", None)],
     ["background", "preliminary data", "competitor", "impact", "own work", "must cite"]),
    ("course", "Course reading list", "Collections for a twelve-week course, a core shelf and further reading.",
     [("Course", None)] + [(f"Week {n}", "Course") for n in range(1, 13)] + [("Core texts", None), ("Further reading", None)],
     ["required", "recommended", "seminar", "assessment", "library copy"]),
    ("systematic-review", "Systematic review", "Collections that follow a review from search results through screening to the included studies.",
     [("Review", None), ("Search results", "Review"), ("Title and abstract screening", "Review"), ("Full text screening", "Review"), ("Included", "Review"), ("Excluded", "Review"), ("Protocol and guidance", None)],
     ["include", "exclude", "maybe", "duplicate", "no full text", "wrong population", "wrong outcome", "risk of bias"]),
    ("journal-article", "Journal article", "Collections for one paper: introduction, methods, results, discussion and the target journal's guidance.",
     [("Paper", None), ("Introduction", "Paper"), ("Methods", "Paper"), ("Results", "Paper"), ("Discussion", "Paper"), ("Reviewer requests", None), ("Journal guidance", None)],
     ["cited", "to cite", "reviewer 1", "reviewer 2", "figure"]),
    ("book-project", "Book project", "Collections for a book by part and chapter, with permissions and archive material.",
     [("Book", None), ("Part I", "Book"), ("Part II", "Book"), ("Part III", "Book"), ("Archive material", None), ("Permissions", None), ("Epigraphs and quotations", None)],
     ["chapter draft", "quotation", "image", "permission asked", "permission granted"]),
    ("lab-group", "Lab group library", "Collections for a research group: techniques, protocols, the group's papers and a journal club shelf.",
     [("Techniques", None), ("Imaging", "Techniques"), ("Molecular", "Techniques"), ("Analysis", "Techniques"), ("Group papers", None), ("Protocols", None), ("Journal club", None)],
     ["protocol", "reagent", "software", "journal club", "group paper"]),
    ("conference-talk", "Conference talk or poster", "Collections for a talk or poster: the slides' sources, the abstract and the venue's earlier work.",
     [("Talk", None), ("Abstract", "Talk"), ("Slides", "Talk"), ("Venue's earlier work", None), ("Follow-up", None)],
     ["on a slide", "background", "question from audience"]),
    ("teaching-portfolio", "Teaching portfolio", "Collections for teaching practice: pedagogy, assessment, course design and evidence.",
     [("Pedagogy", None), ("Assessment", None), ("Course design", None), ("Evidence and feedback", None)],
     ["active learning", "assessment", "inclusion", "feedback"]),
    ("policy-brief", "Policy brief", "Collections for a policy brief: evidence base, official documents, case studies and press.",
     [("Brief", None), ("Evidence base", "Brief"), ("Official documents", "Brief"), ("Case studies", "Brief"), ("Press and commentary", None)],
     ["evidence", "official", "case study", "press", "contested"]),
]

TYPES = [("article", 55), ("book", 12), ("incollection", 10), ("inproceedings", 10), ("techreport", 6), ("phdthesis", 4), ("misc", 3)]


def pick_type(rng):
    n = rng.randint(1, sum(w for _, w in TYPES))
    for t, w in TYPES:
        n -= w
        if n <= 0:
            return t
    return "article"


def people(rng, n):
    seen, out = set(), []
    while len(out) < n:
        p = (rng.choice(FAMILY), rng.choice(GIVEN))
        if p not in seen:
            seen.add(p)
            out.append(p)
    return out


def tex(s):
    return s.replace("&", "\\&").replace("%", "\\%").replace("#", "\\#")


def names(ps):
    return " and ".join(f"{f}, {g}" if g else "{" + f + "}" for f, g in ps)


def entry(kind, key, fields):
    body = ",\n".join(f"  {k} = {{{v}}}" for k, v in fields.items() if v)
    return f"@{kind}{{{key},\n{body}\n}}\n"


def make_records(spec):
    rng = random.Random(spec["seed"])
    recs, titles = [], set()
    for c in spec.get("classics", []):
        kind, title, authors, year, place, press, tags, coll = c
        recs.append({"key": f"classic{len(recs) + 1}", "kind": kind, "tags": tags, "home": coll,
                     "fields": {"author": names(authors), "title": tex(title), "year": year, "address": place, "publisher": press,
                                "keywords": ", ".join(tags)}})
        titles.add(title)
    while len(recs) < spec["count"] + len(spec.get("classics", [])):
        kind = pick_type(rng)
        subj, place = rng.choice(spec["subjects"]), rng.choice(spec["places"])
        title = f"{rng.choice(spec['verbs'])} {subj} in {place}"
        if title in titles:
            title = f"{title}: {rng.choice(['a comparison', 'new evidence', 'a field study', 'lessons from a decade', 'an open dataset', 'a second look'])}"
        if title in titles:
            continue
        titles.add(title)
        title = title[0].upper() + title[1:]
        year = str(rng.randint(1994, 2026))
        tags = rng.sample(spec["tags"], rng.randint(1, 3))
        authors = people(rng, rng.choice([1, 2, 2, 3, 3, 4, 5, 6]))
        f = {"author": names(authors), "title": tex(title), "year": year, "keywords": ", ".join(tags)}
        if kind == "article":
            f.update({"journal": rng.choice(spec["journals"]), "volume": str(rng.randint(1, 48)), "number": str(rng.randint(1, 12)),
                      "pages": (lambda a: f"{a}--{a + rng.randint(6, 28)}")(rng.randint(1, 900))})
        elif kind == "book":
            f.update({"publisher": rng.choice(PRESSES), "address": rng.choice(PLACES)})
        elif kind == "incollection":
            f.update({"booktitle": tex(f"{rng.choice(['Handbook of', 'Perspectives on', 'New Directions in'])} {rng.choice(spec['subjects'])}".title()),
                      "editor": names(people(rng, 2)), "publisher": rng.choice(PRESSES), "address": rng.choice(PLACES),
                      "pages": (lambda a: f"{a}--{a + rng.randint(12, 30)}")(rng.randint(1, 400))})
        elif kind == "inproceedings":
            f.update({"booktitle": f"Proceedings of the {rng.randint(3, 31)}th Meeting on {rng.choice(spec['subjects']).title()}",
                      "pages": (lambda a: f"{a}--{a + rng.randint(4, 10)}")(rng.randint(1, 300))})
        elif kind == "techreport":
            f.update({"institution": f"{rng.choice(PLACES)} {rng.choice(['City Council', 'Research Institute', 'Observatory', 'Data Office'])}",
                      "number": f"TR-{year}-{rng.randint(1, 99):02d}"})
        elif kind == "phdthesis":
            f.update({"school": f"University of {rng.choice(PLACES)}"})
        else:
            f.update({"howpublished": "Dataset", "publisher": f"{rng.choice(PLACES)} Open Data"})
        recs.append({"key": f"{spec['id'].split('-')[0]}{len(recs) + 1}", "kind": kind, "tags": tags, "fields": f})
    return recs, rng


def bibtex(recs):
    return "\n".join(entry(r["kind"], r["key"], r["fields"]) for r in recs)


def settle(conn):
    conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")


def build_library(work, build):
    os.environ["FORMCITE_DATA_DIR"] = str(work)
    for name in list(sys.modules):
        if name == "app" or name.startswith("app."):
            del sys.modules[name]
    sys.path.insert(0, str(ROOT / "backend"))
    from app.services import library
    from app.store import collections, notes, tags
    with library._session() as (_, conn):
        build(conn, collections, notes, tags)
    library.close_all()
    db = work / "Library" / "library.sqlite"
    c = sqlite3.connect(db)
    c.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    c.execute("PRAGMA journal_mode=DELETE")
    c.execute("VACUUM")
    c.close()
    return db


def make_collections(conn, collections, rows):
    ids = {}
    for name, parent, *_ in rows:
        ids[name] = collections.create(conn, name, parent_id=ids[parent] if parent else None)["id"]
    return ids


def build_demo(spec):
    recs, rng = make_records(spec)
    out = DEMOS / spec["id"]
    out.mkdir(parents=True, exist_ok=True)
    (out / "references.bib").write_text(bibtex(recs), encoding="utf-8")
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)

        def build(conn, collections, notes, tags):
            from app.services.transfer import import_file
            res = import_file(conn, str(out / "references.bib"), "bibtex", keywords_as_tags=True)
            if len(res["added"]) != len(recs):
                raise SystemExit(f"{spec['id']}: imported {len(res['added'])} of {len(recs)}")
            ids = make_collections(conn, collections, spec["collections"])
            for r, item in zip(recs, res["added"]):
                homes = [n for n, _, want in spec["collections"] if want and set(want) & set(r["tags"])]
                if r.get("home"):
                    homes.append(r["home"])
                if not homes:
                    homes = ["To read"] if "To read" in ids else []
                for h in homes[:2]:
                    collections.add_items(conn, ids[h], [item])
            for item in rng.sample(res["added"], 30):
                notes.create(conn, item, rng.choice(spec["notes"]))

        db = build_library(work, build)
        target = out / "library"
        if target.exists():
            shutil.rmtree(target)
        target.mkdir()
        shutil.copy2(db, target / "library.sqlite")
    about = {"id": spec["id"], "name": spec["name"], "description": spec["description"], "kind": "demo",
             "library_name": spec["library"], "references": len(recs), "collections": len(spec["collections"]),
             "notes": 30, "licence": "GPL-3.0-only",
             "credit": "Invented references written for FormCite by nodemode.ai" + ("; the classic histories are public-domain works, cited by their first editions" if spec.get("classics") else "") + ". No DOI is given, so no reference points at a real work it does not describe.",
             "files": {"import": "references.bib", "library": "library/library.sqlite"}}
    (out / "about.json").write_text(json.dumps(about, indent=2) + "\n", encoding="utf-8")


def build_starter(sid, name, desc, rows, tagnames):
    out = STARTERS / sid
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)

        def build(conn, collections, notes, tags):
            make_collections(conn, collections, rows)
            for t in tagnames:
                tags.ensure(conn, t)
            conn.commit()

        db = build_library(work, build)
        shutil.copy2(db, out / "library.sqlite")
    meta = {"id": sid, "name": name, "description": desc, "kind": "starter", "collections": [n for n, _ in rows],
            "tags": tagnames, "licence": "GPL-3.0-only", "credit": "Written for FormCite by nodemode.ai",
            "file": "library.sqlite"}
    (out / "about.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    for spec in (URBAN, HISTORY, LAB):
        build_demo(spec)
    for s in STARTER_SETS:
        build_starter(*s)
