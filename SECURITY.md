# Security policy

## Supported versions

Security fixes go into the newest release. Please update before reporting, and
check whether the problem is still there.

| Version | Supported |
| --- | --- |
| Latest release | Yes |
| Anything older | No |

## Reporting a vulnerability

**Do not open a public issue for a security problem.** Use GitHub's private
reporting instead: on the repository's **Security** tab, choose **Report a
vulnerability**. Include what you found, the steps to reproduce it, the version
and platform, whether you ran the desktop shell or a source checkout opened in a
browser, and what an attacker could do with it and what they need first (a web page
you visit, a program on the same computer).

You can expect an acknowledgement within a week. We will keep you informed while it
is fixed and credit you, unless you would rather not be named.

## What counts

FormCite runs on your own machine, so the things that matter most are the ways
something could reach it from outside:

- **The engine** listens on loopback (port 8330). Anything that makes it reachable
  from another machine, or lets a web page on another origin drive it.
- **Your library**: anything that lets a program or web page other than FormCite's
  own window read or change what FormCite keeps on your computer.
- **Secrets**: anything that leaks a credential FormCite is given.

FormCite is a scaffold today. It has an engine skeleton that answers
`GET /api/health` and no features that hold a library or secrets yet, so this list
describes what the policy covers as the app grows.

Bugs that need someone to already control your machine, or to run a modified build
of FormCite, are ordinary bugs: please open an issue for those.

## Trust model

FormCite has three parts on one computer: the window (`frontend`), the engine
(`backend`, a local HTTP server) and the desktop shell (`src-tauri`). This is the
summary of the intended model.

### The engine listens on this computer only

The engine is meant to bind `127.0.0.1` and nothing else (`backend/formcite_engine.py`). A page on another machine therefore cannot reach it.

### Network

FormCite has no telemetry, no crash reporting and no update check.

## Outside this policy

A program you chose to run acts with your user's rights; what it does is that program's behaviour and not a flaw in FormCite.
