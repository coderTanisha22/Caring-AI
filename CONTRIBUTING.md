# Contributing to Caring-AI

Thank you for taking the time to contribute! 🎉 Bug fixes, features, tests,
translations and documentation are all welcome.

Please read this guide before your first contribution. By taking part you agree to
the [Code of Conduct](CODE_OF_CONDUCT.md).

---

# Development Setup

You need **Python 3.11+**, **Node.js 22** (18 and 20 should also work) and Git.
**You do not need an API key.** Without one, the app uses built-in explanations,
and all the tests run offline.

Fork the repository on GitHub first, then:

```bash
git clone https://github.com/<you>/Caring-AI.git
cd Caring-AI
git remote add upstream https://github.com/coderTanisha22/Caring-AI.git
```

## Backend

```bash
python3 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt  # the app plus the test tools
python backend/main.py               # http://localhost:8000
```

The API docs are at <http://localhost:8000/docs>. Restart the server after
changing Python code.

## Frontend

In a second terminal, with the backend still running:

```bash
cd frontend
npm ci
npm run dev                          # http://localhost:8080
```

Open <http://localhost:8080> and pick a demo account. The dev server forwards API
calls to the backend on port 8000.

## Docker

Runs the whole app, with the frontend already built:

```bash
docker compose -f docker/docker-compose.yml up --build   # http://localhost:8001
```

## Good to know

| You see | Why |
| :--- | :--- |
| `AUTH_SECRET_KEY is not set` in the log | Normal. You are logged out when the backend restarts. Set it in `.env` to stay logged in. |
| `Frontend dist not found` in the log | Normal when you use `npm run dev`. |
| Gemini is disabled | Normal. To try it, copy `.env.example` to `.env`, set `GEMINI_ENABLED=true` and add your own key. |
| Alerts come and go | The simulator moves through normal, inactive and irregular phases every 105 seconds. |
| No alert when you need one | Log in as the supervisor and click **Generate Demo Alert**. |
| JSON after refreshing `/alerts` or `/activity` on port 8000 | A known problem. Open `/` instead, or use the dev server. |

---

# Where Things Are

| Path | What it does |
| :--- | :--- |
| `backend/app/api/router.py` | All API routes, login checks and role checks |
| `backend/app/services/simulator.py` | Creates fake activity and keeps recent events in memory |
| `backend/app/services/behaviour.py` | Expected activity for each part of the day |
| `backend/app/services/anamoly.py` | The anomaly rules (the file name is misspelled) |
| `backend/app/services/alert_service.py` | Turns anomalies into alerts and tracks handled ones |
| `backend/app/services/gemini_client.py` | Explanations for each role, from Gemini or built in |
| `backend/app/services/auth_service.py` | Password hashes and login tokens |
| `backend/app/db/database.py`, `services/persistence.py` | Database tables and helpers; **not connected to the app yet** |
| `backend/tests/` | Backend tests |
| `frontend/src/pages/`, `components/dashboard/` | Pages and dashboard widgets |
| `frontend/src/contexts/RoleContext.tsx` | Login state and the current user |
| `frontend/src/lib/api.ts` | `apiFetch`, which adds the login token. Use it for every API call |
| `frontend/src/components/ui/` | Shared [shadcn/ui](https://ui.shadcn.com) components; rarely need changes |
| `frontend/src/test/` | Frontend tests |

Some backend files are empty placeholders.

---

# Claiming an Issue

1. **Find an issue.** New here? Start with
   [`good first issue`](https://github.com/coderTanisha22/Caring-AI/labels/good%20first%20issue).
2. **Ask for it.** Comment with a short plan (2–3 lines on how you would do it).
   The maintainer assigns it, usually first come, first served, but a clear plan
   beats "can I work on this?".
3. **Wait to be assigned before opening a pull request.** Pull requests for
   someone else's issue, or with no issue, may be closed. Typos and one-line doc
   fixes are the exception.
4. **Hold at most 2 issues at a time**, and only one `level: hard`.
5. **Keep it moving.** After **7 days** without a pull request or an update, the
   issue may go to someone else. Busy? Just say so in a comment.
6. **Have your own idea?** Open an issue from a template and wait for
   `status: approved` before starting.

## Labels

| Label | Meaning |
| :--- | :--- |
| `good first issue` | Small and well defined, good for a first pull request |
| `help wanted` | Extra attention is needed |
| `level: easy` / `medium` / `hard` | Expected difficulty |
| `type: bug` / `feature` / `enhancement` / `docs` / `test` / `refactor` / `security` | Kind of change |
| `module: backend` / `frontend` / `anomaly` / `alerts` / `auth` / `ai-explanations` / `ci-docs` | Part of the project |
| `status: needs triage` / `approved` / `in progress` / `blocked` | Where the issue stands |
| `SWoC` | Counts for Social Winter of Code |

The maintainer applies the labels. Program points follow the program's own rules,
so please don't ask for label changes on your own pull request.

---

# Branches and Commits

Create a branch from the latest `main`:

```bash
git fetch upstream
git switch -c fix/<short-description> upstream/main
```

Use one of these prefixes: `feature/`, `fix/`, `docs/`, `refactor/`, `test/`,
`chore/`. For example `feature/snooze-alerts` or `fix/alert-timestamps`.

Write commit messages that say what changed:

```
feat: let caregivers snooze an alert
fix: show the alert time on the alerts page
docs: explain the simulator phases
test: cover the evening routine check
```

Avoid messages like `update`, `changes` or `final`.

---

# Testing

Run what applies to your change before you open a pull request. CI runs all of it.

```bash
# From the project folder, with the virtual environment active
pytest

# In frontend/
npm run lint      # warnings are fine, errors are not
npm test
npm run build
```

- New behaviour needs a test, and a bug fix needs a test that fails without it.
- Tests must not need an API key or the network, and must not depend on the time
  of day. `test_anomaly.py` shows how to build events with fixed times.
- A new API route must require login. `test_auth.py` fails until you list it there.
- Use only made-up people and data.

---

# Pull Requests

Before you open one, check that:

- the issue is assigned to you, and the description says `Closes #<issue>`;
- your branch is up to date with `main`;
- the tests pass and the docs match your change;
- you filled in the template, with screenshots for visual changes.

Keep it **small and focused**: one issue per pull request, no unrelated
reformatting, and no new dependencies unless the issue agreed on them.

This project is about people's care, so also keep these rules:

- Explanations describe behaviour. They never diagnose or give medical advice.
- Don't send more data to Gemini without agreeing on it in the issue first.
- If you change an anomaly threshold, explain why and test both sides of it.

## Using AI tools

AI assistants are fine, but you are responsible for every line. Understand it, test
it, and be ready to explain it in review. Say so in the pull request if AI wrote a
significant part. Pull requests that are clearly unreviewed AI output (invented
APIs, unrelated changes, failing tests) will be closed.

## Review

There is one reviewer, so please be patient. The target for a first review is 3–5
days during SWoC. Push fixes to the same branch instead of opening a new pull
request, reply to each comment, then ask for another review. Pull requests with no
reply for **14 days** may be closed; you can reopen them when you are back.

---

# When CI Fails

Open the failed check and see **which step** failed.

| Check | Run it yourself |
| :--- | :--- |
| `lint` | `pipx run ruff check --select E9,F63,F7,F82 .` |
| `backend` | `pytest` (CI uses Python 3.11 and 3.13) |
| `frontend` | `npm ci`, `npm run lint`, `npm test`, `npm run build` in `frontend/` |
| `docker` | `docker build -f docker/Dockerfile -t caring-ai .` |
| `Analyze` (CodeQL) | Read the alert it links to. Ask in the pull request if it looks wrong. |

If a step failed while downloading something (`503`, `timed out`, `Could not
resolve host`), it is probably an outage and not your code. Check
<https://www.githubstatus.com>, wait, and comment on the pull request if it needs a
re-run. Don't change your code to work around it.

Stuck? Ask in the pull request. Include the error and what you tried.

---

# Getting Help

See [SUPPORT.md](SUPPORT.md). Report security problems privately, as described in
[SECURITY.md](SECURITY.md).
