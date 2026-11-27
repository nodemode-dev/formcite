# FormCite documents

| Page | What it covers |
| --- | --- |
| [SCHEMA.md](SCHEMA.md) | the library database: tables, columns, migrations |
| [RECORD.md](RECORD.md) | the reference record (CSL-JSON), its fields, how it is cleaned, and the mapping to FormTxt's sources |
| [IMPORT_EXPORT.md](IMPORT_EXPORT.md) | importing and exporting, import batches, the routes and verbs |
| [FORMAT_BIBTEX.md](FORMAT_BIBTEX.md) | the BibTeX reader and writer, with sources and what a round trip loses |
| [FORMAT_RIS.md](FORMAT_RIS.md) | the RIS reader and writer, with sources and what a round trip loses |
| [FORMAT_CSLJSON.md](FORMAT_CSLJSON.md) | the CSL-JSON reader and writer |
| [FORMAT_FORMTXT.md](FORMAT_FORMTXT.md) | the FormTxt sources format |
| [DUPLICATES.md](DUPLICATES.md) | how duplicates are found and merged |
| [FORMATTING.md](FORMATTING.md) | citations and bibliographies: the service, routes, verbs and the FormTxt style map |
| [STYLE_ENGINE.md](STYLE_ENGINE.md) | the pinned style engine, its limits, the regression set and how to move its version |
| [NETWORK.md](NETWORK.md) | the rules for every outbound call, the switches, the call log, the contact address and the declared services |
| [LOOKUP.md](LOOKUP.md) | adding a reference by identifier: the kinds, what is guessed and refused, the routes and verbs |
| [LOOKUP_DOI.md](LOOKUP_DOI.md) | lookup by DOI through doi.org, Crossref and DataCite |
| [LOOKUP_ARXIV.md](LOOKUP_ARXIV.md) | lookup by arXiv identifier |
| [LOOKUP_ISBN.md](LOOKUP_ISBN.md) | lookup by ISBN through Open Library, with the check digit rules |
| [LOOKUP_PUBMED.md](LOOKUP_PUBMED.md) | lookup by PubMed ID through NCBI E-utilities |
| [IDENTIFY_PDF.md](IDENTIFY_PDF.md) | finding an identifier in a dropped PDF, looking it up and attaching the file |
| [SERVICE_TOKENS.md](SERVICE_TOKENS.md) | how another app or an agent asks for a token, how a person approves, denies and revokes |
| [CITE_SERVICE.md](CITE_SERVICE.md) | the cite service at `/api/cite/v1`: reads, formatting, writes, the write log |
| [MCP.md](MCP.md) | the MCP server: its tools, which are read-only, and the stdio transport |
| [MCP_HTTP.md](MCP_HTTP.md) | the MCP server over local HTTP at `/mcp` |
| [AGENTS_INSTALL.md](AGENTS_INSTALL.md) | what `./formcite agents install` writes for each agent client and how to undo it |
| [WINDOW.md](WINDOW.md) | the window: the three panes, adding, trash, duplicates, preferences, opening attachments |
