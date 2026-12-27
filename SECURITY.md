# Security Policy

Caring-AI is a prototype that uses simulated data. The public demo accounts and
their passwords are listed in the README, so **never put real personal or health
data into it**, including the live demo.

## Reporting a vulnerability

**Please do not open a public issue, discussion or pull request for a security
problem.**

Report it privately through GitHub:
**[Report a vulnerability](https://github.com/coderTanisha22/Caring-AI/security/advisories/new)**
(Security tab → "Report a vulnerability").

Please include:

- what an attacker can do, and what they need first (for example a demo login);
- steps to reproduce it, on your own copy rather than the live demo;
- the commit you tested (`git rev-parse --short HEAD`);
- any fix you suggest.

## What to expect

There is one maintainer, so these are targets, not guarantees:

| Step | Target |
| :--- | :--- |
| Acknowledge your report | within 3 days |
| Confirm or decline the issue | within 7 days |
| Fix or mitigation for confirmed serious issues | within 30 days |

You will be credited in the advisory unless you prefer otherwise.

## Supported versions

There are no versioned releases. Security fixes are made on `main` only.

## Scope

In scope, for example:

- reading files or data you should not have access to;
- getting around login, or acting as another user or role;
- code or HTML injection, including through ingested data or Gemini's answers;
- leaking `GEMINI_API_KEY`, `AUTH_SECRET_KEY` or password hashes.

Out of scope:

- logging in with the published demo accounts;
- denial of service against the live demo (please do not test this);
- problems in dependencies that do not affect Caring-AI. Dependabot tracks those.

## Secrets

Never commit API keys. `.env` is git-ignored; use `.env.example` as the template.
If you push a key by accident, revoke it at the provider straight away. Removing
the commit is not enough, because it stays in git history and in forks.
