TEXT = "text"
NAME = "name"
DATE = "date"
NUMBER = "number"
KINDS = (TEXT, NAME, DATE, NUMBER)

ITEM_TYPES = (
    "article", "article-journal", "article-magazine", "article-newspaper", "bill", "book", "broadcast",
    "chapter", "classic", "collection", "dataset", "document", "entry", "entry-dictionary",
    "entry-encyclopedia", "event", "figure", "graphic", "hearing", "interview", "legal_case",
    "legislation", "manuscript", "map", "motion_picture", "musical_score", "pamphlet", "paper-conference",
    "patent", "performance", "periodical", "personal_communication", "post", "post-weblog", "regulation",
    "report", "review", "review-book", "software", "song", "speech", "standard", "thesis", "treaty",
    "webpage",
)

ALL = None
SERIAL = ("article-journal", "article-magazine", "article-newspaper", "periodical", "review", "review-book")
IN_BOOK = ("chapter", "entry", "entry-dictionary", "entry-encyclopedia", "paper-conference")
PUBLISHED = (
    "book", "chapter", "collection", "dataset", "entry-dictionary", "entry-encyclopedia", "manuscript", "map",
    "musical_score", "pamphlet", "paper-conference", "report", "software", "standard", "thesis",
)

FIELDS = (
    ("title", TEXT, ALL),
    ("title-short", TEXT, ALL),
    ("container-title", TEXT, ALL),
    ("container-title-short", TEXT, SERIAL),
    ("collection-title", TEXT, ALL),
    ("author", NAME, ALL),
    ("editor", NAME, ALL),
    ("translator", NAME, ALL),
    ("container-author", NAME, IN_BOOK),
    ("collection-editor", NAME, ALL),
    ("director", NAME, ("motion_picture", "broadcast")),
    ("interviewer", NAME, ("interview",)),
    ("recipient", NAME, ("personal_communication",)),
    ("reviewed-author", NAME, ("review", "review-book")),
    ("issued", DATE, ALL),
    ("accessed", DATE, ALL),
    ("event-date", DATE, ("paper-conference", "event", "speech", "performance")),
    ("original-date", DATE, ALL),
    ("publisher", TEXT, ALL),
    ("publisher-place", TEXT, ALL),
    ("event-title", TEXT, ("paper-conference", "event", "speech", "performance")),
    ("event-place", TEXT, ("paper-conference", "event", "speech", "performance")),
    ("genre", TEXT, ALL),
    ("medium", TEXT, ALL),
    ("edition", NUMBER, PUBLISHED),
    ("volume", NUMBER, ALL),
    ("number-of-volumes", NUMBER, PUBLISHED),
    ("issue", NUMBER, SERIAL),
    ("page", NUMBER, ALL),
    ("number-of-pages", NUMBER, PUBLISHED),
    ("number", NUMBER, ALL),
    ("collection-number", NUMBER, ALL),
    ("chapter-number", NUMBER, IN_BOOK),
    ("DOI", TEXT, ALL),
    ("ISBN", TEXT, PUBLISHED),
    ("ISSN", TEXT, SERIAL),
    ("PMID", TEXT, SERIAL),
    ("PMCID", TEXT, SERIAL),
    ("URL", TEXT, ALL),
    ("language", TEXT, ALL),
    ("abstract", TEXT, ALL),
    ("note", TEXT, ALL),
    ("keyword", TEXT, ALL),
    ("source", TEXT, ALL),
    ("archive", TEXT, ALL),
    ("archive_location", TEXT, ALL),
    ("call-number", TEXT, ALL),
    ("license", TEXT, ALL),
)

KIND_OF = {name: kind for name, kind, _ in FIELDS}
NAME_FIELDS = tuple(name for name, kind, _ in FIELDS if kind == NAME)
DATE_FIELDS = tuple(name for name, kind, _ in FIELDS if kind == DATE)
NUMBER_FIELDS = tuple(name for name, kind, _ in FIELDS if kind == NUMBER)
TEXT_FIELDS = tuple(name for name, kind, _ in FIELDS if kind == TEXT)


def fields_for(item_type: str) -> tuple[str, ...]:
    return tuple(name for name, _, types in FIELDS if types is ALL or item_type in types)
