from app.lookup.doi_shape import ITEM_TYPES, tidy, with_orcids

TYPES = {
    "Audiovisual": "motion_picture",
    "Award": "document",
    "Book": "book",
    "BookChapter": "chapter",
    "Collection": "collection",
    "ComputationalNotebook": "software",
    "ConferencePaper": "paper-conference",
    "ConferenceProceeding": "book",
    "DataPaper": "article-journal",
    "Dataset": "dataset",
    "Dissertation": "thesis",
    "Event": "event",
    "Image": "graphic",
    "Instrument": "document",
    "InteractiveResource": "webpage",
    "Journal": "periodical",
    "JournalArticle": "article-journal",
    "Model": "document",
    "OutputManagementPlan": "document",
    "PeerReview": "review",
    "PhysicalObject": "document",
    "Preprint": "article",
    "Project": "document",
    "Report": "report",
    "Service": "document",
    "Software": "software",
    "Sound": "song",
    "Standard": "standard",
    "StudyRegistration": "document",
    "Text": "document",
    "Workflow": "software",
    "Other": "document",
}


def _type(types) -> str | None:
    if not isinstance(types, dict):
        return None
    general = TYPES.get(types.get("resourceTypeGeneral") or "")
    citeproc = types.get("citeproc")
    if general in (None, "document") and citeproc in ITEM_TYPES:
        return citeproc
    return general


def _orcid(creator: dict) -> str | None:
    for ident in creator.get("nameIdentifiers") or []:
        if isinstance(ident, dict) and str(ident.get("nameIdentifierScheme", "")).upper() == "ORCID":
            return ident.get("nameIdentifier")
    return None


def _names(people) -> list[dict]:
    out = []
    for person in people or []:
        if not isinstance(person, dict):
            continue
        if person.get("nameType") == "Organizational" or not (person.get("familyName") or person.get("givenName")):
            name = {"literal": person.get("name")} if isinstance(person.get("name"), str) else {}
        else:
            name = {"family": person.get("familyName"), "given": person.get("givenName")}
        found = _orcid(person)
        if found:
            name["ORCID"] = found
        if any(isinstance(v, str) and v for v in name.values()):
            out.append(name)
    return out


def _title(titles) -> str | None:
    plain = [t.get("title") for t in titles or [] if isinstance(t, dict) and not t.get("titleType")]
    every = [t.get("title") for t in titles or [] if isinstance(t, dict)]
    return next((t for t in plain + every if isinstance(t, str) and t.strip()), None)


def _issued(attrs: dict):
    for entry in attrs.get("dates") or []:
        if isinstance(entry, dict) and entry.get("dateType") == "Issued" and isinstance(entry.get("date"), str):
            return entry["date"][:10]
    year = attrs.get("publicationYear")
    return str(year) if isinstance(year, (int, str)) and str(year).strip() else None


def _abstract(descriptions) -> str | None:
    for entry in descriptions or []:
        if isinstance(entry, dict) and entry.get("descriptionType") == "Abstract":
            text = entry.get("description")
            if isinstance(text, str) and text.strip():
                return text
    return None


def _publisher(value) -> str | None:
    if isinstance(value, dict):
        return value.get("name")
    return value if isinstance(value, str) else None


def to_csl(answer: dict) -> dict:
    attrs = ((answer or {}).get("data") or {}).get("attributes") if isinstance(answer, dict) else None
    if not isinstance(attrs, dict):
        return {}
    container = attrs.get("container") if isinstance(attrs.get("container"), dict) else {}
    first, last = container.get("firstPage"), container.get("lastPage")
    raw = {
        "type": _type(attrs.get("types")),
        "title": _title(attrs.get("titles")),
        "author": _names(attrs.get("creators")),
        "publisher": _publisher(attrs.get("publisher")),
        "issued": _issued(attrs),
        "abstract": _abstract(attrs.get("descriptions")),
        "URL": attrs.get("url"),
        "language": attrs.get("language"),
        "container-title": container.get("title"),
        "volume": container.get("volume"),
        "issue": container.get("issue"),
        "page": f"{first}-{last}" if first and last else first,
    }
    issued = raw["issued"]
    raw["issued"] = {"raw": issued} if isinstance(issued, str) else None
    return with_orcids(tidy(raw), raw)
