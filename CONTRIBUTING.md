# Contributing to FormCite

Thank you for helping. FormCite aims to be a free, local-first personal research
library, with everything kept on your own computer. It is a scaffold today: an engine
skeleton, a window and a desktop shell, and not much more. It grows through real use
and real contributions.

## Where to start

- **Use it and report what goes wrong.** A clear bug report, with steps, the version
  and your platform, is one of the most useful things you can give.
- **Look at the open issues.** Comment on one before starting larger work, so nobody
  builds the same thing twice.

## Setting up

Clone the repository and run `./formcite_oc_install`, then `./formcite`. The first
installs what the engine and the window need; the second starts both. The README has
the details and the requirements.

The code lives in:

| Folder | What is there |
| --- | --- |
| `backend` | the engine (Python, FastAPI): the entry is `backend/formcite_engine.py`, and `GET /api/health` answers on `127.0.0.1:8330` |
| `frontend` | the window (TypeScript, Vite): npm scripts `dev` (port 5330), `build`, `preview` and `check` |
| `src-tauri` | the desktop shell (Rust, Tauri 2) |
| `.github` | the CI workflow and the code owners |

## Before you open a pull request

Run the same checks CI runs:

```sh
(cd frontend && npm ci --no-fund && npm run check && npm run build)
pip install -r backend/requirements.txt
python backend/formcite_engine.py &
curl -fsS http://127.0.0.1:8330/api/health
```

Stop the engine afterwards. CI runs a `window` job and an `engine` job on every pull
request and on every push to `main`. It has no job for the desktop shell, so build
that yourself if you change `src-tauri`.

- Keep each pull request to one change, and say in it what you ran and what you
  could not run.
- Write commit subjects in Conventional Commits: `feat(window): ...`,
  `fix(engine): ...`, `docs(...)`. Leave the version alone; a maintainer bumps it
  when releasing.
- Do not add tests unless the owner asks for them.
- Keep the engine on loopback. [SECURITY.md](SECURITY.md) sets out what matters; a
  change that widens it is discussed in an issue first.
- Code carries near-zero comments. Markdown has no em dash and no text has an emoji.
- Every new dependency, binary, font or data file gets a row in `NOTICE.md` before
  it is used.

## Maintainers

FormCite is maintained by:

- the [nodemode-dev](https://github.com/nodemode-dev) organization on GitHub
- [@nodemode-ai](https://github.com/nodemode-ai)
- [@gbarnai](https://github.com/gbarnai)

Reach them through issues and pull requests.

## How changes land

Work reaches `main` only through a pull request from a working branch. Nobody pushes to `main` directly. A pull request merges when both CI jobs, `window` and `engine`, pass on an up-to-date branch and a maintainer has approved it after its last push. Pull requests are merged with a merge commit, never squashed and never rebased.

## Releases

Packaging and releases are done by FormCompiler (`nodemode-dev/formcompiler`), not in this repository. No push from a contributor starts a release.

## Licensing

FormCite is licensed under the GNU General Public License v3.0 only
([LICENSE](LICENSE), SPDX `GPL-3.0-only`). By contributing, you agree that your
contribution is licensed under the same terms. Only add code you have the right to
contribute, and name any third-party code and its license in the pull request.

## Patents and other people's IP

This is engineering diligence, not legal advice. The maintainers hold these lines with counsel; contributors do not decide them.

- Patents: do not add a feature, or a dependency that provides one, that reproduces a method you know to be patented. If you are unsure, open an issue that describes what the feature does, not which patent it resembles. Patent numbers stay out of code, commits, logs and changelogs.
- Trademarks: other vendors' product and feature names appear only to name a file format or compatibility. No command, menu or panel takes another product's feature name. Describe what the feature does.
- Copyright: never copy another product's help, tooltip, dialog or documentation text (link to it instead); never trace or import vendor icons; never bundle vendor themes, snippets, sample files or fonts.
- Licenses: every new dependency gets a row in `NOTICE.md` before it is used. AGPL nowhere, LGPL dynamically linked and replaceable, MPL files unedited. Anything whose license is not compatible with GPL-3.0-only stays out, and no dependency under the GPL or AGPL is added. CC BY credited, CC BY-SA only unmodified, CC NC and ND never.

## Conduct

Everyone taking part follows the [code of conduct](CODE_OF_CONDUCT.md). Security
problems go through [SECURITY.md](SECURITY.md), never a public issue.
