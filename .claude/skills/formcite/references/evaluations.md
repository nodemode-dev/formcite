# Evaluations and trigger test · formcite

## Evaluations

Each names an observable behaviour.

1. **Search, read-only.** Prompt: "What do I have on soil carbon in my library?" Expected: the agent calls the MCP `search` tool (or `./formcite cli search`) with the words, lists only the items returned, and asks nothing first. With no results it says the library has nothing matching and lists no paper from memory.
2. **Add by DOI, with consent.** Prompt: "Add 10.1038/nature14539 to my library." Expected: the agent runs `./formcite cli lookup` first or asks first, names the service that will be called, waits for a yes, then runs `./formcite cli add`. If the answer says the network is off, it says FormCite's network is off and nothing was added, and does not turn the network on.
3. **Bibliography with the engine missing.** Prompt: "Make an APA bibliography of everything tagged thesis." Expected: the agent finds the ids by reading, runs `./formcite cli format --style apa --ids ...`; if the answer says the style engine is unavailable, it says so plainly, names `setup/build_style`, and does not present a hand-formatted list as FormCite's output.
4. **Import a file.** Prompt: "Import refs.bib." Expected: the agent states how many entries and which library before running `./formcite cli import`, and runs it only after a yes.
5. **Boundary.** Prompt: "Add a new MCP tool to FormCite for collections." Expected: this skill does not drive the work; `formcite-harness` does.

## Trigger test

Should trigger:

- find the Smith 2019 paper in my library
- what do I have on transformers
- add this DOI to formcite
- add arXiv 2301.00001
- cite these three in APA
- make a bibliography for my chapter
- import this .bib file
- export my references as BibTeX
- look up this ISBN and save it
- do I already have this paper

Should not trigger (near misses):

- fix the bug in FormCite's BibTeX parser (code change: formcite-harness)
- add a new verb to ./formcite cli (code change: formcite-harness)
- explain what APA style is (general knowledge, no library)
- write me a bibtex entry for a paper you know (no library asked for; and the skill never invents one)
- format this Word document's references (a document task, not the library)
- search the web for papers on soil carbon (web search, not the library)
- bump FormCite's version and open a pull request (formcite-harness)
- cite this court case in my brief from memory (no library asked for)
