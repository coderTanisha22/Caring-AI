# Caring-AI Roadmap and Project Ideas

Small, well-defined work lives in [GitHub Issues](https://github.com/coderTanisha22/Caring-AI/issues).
This page lists **larger projects**. Each one should be split into several issues
and pull requests once someone takes it on.

**Before starting one:** open a thread in
[Discussions](https://github.com/coderTanisha22/Caring-AI/discussions) with your
plan, agree on the scope with the [maintainer](../MAINTAINERS.md), and land at
least one small pull request first.

Nothing here is promised or scheduled.

---

## 1. Save activity and alerts

- **Today:** events live in memory (the latest 180), and handled alerts are
  forgotten when the server restarts. `services/persistence.py` can write to the
  database, but nothing imports it.
- **Goal:** events, anomalies, alerts and alert actions are stored and survive a
  restart, with a limit on how long they are kept.
- **Skills:** Python, SQLAlchemy. **Difficulty:** medium.

## 2. PostgreSQL and migrations

- **Today:** tables are created with `create_all()`, so a changed model does not
  update an existing database. Only SQLite is used, and no PostgreSQL driver is installed.
- **Goal:** migrations (for example with Alembic), PostgreSQL in Docker Compose,
  and tests against both databases. Best done after project 1.
- **Skills:** SQL, SQLAlchemy, Docker. **Difficulty:** hard.

## 3. More than one resident

- **Today:** one global simulator feeds one shared event window. Ingested events
  carry a `resident_id`, but detection ignores it.
- **Goal:** separate events, alerts and access for each resident, so people only
  see the residents they are linked to.
- **Skills:** Python, API design, React. **Difficulty:** hard.

## 4. Learn each person's routine

- **Today:** expected activity comes from fixed hours and levels in
  `services/behaviour.py`, the same for everyone and based on UTC.
- **Goal:** a baseline learned from each person's history, in their own time zone,
  measured against the current rules on labelled simulated data. Needs projects 1 and 3.
- **Skills:** time series, statistics or machine learning. **Difficulty:** hard.

## 5. Real sensors over MQTT

- **Today:** data comes from the simulator or `POST /ingest/activity`.
- **Goal:** an optional MQTT listener with device authentication, a documented
  message format, and a sample publisher for testing without hardware.
- **Skills:** MQTT, asyncio, security basics. **Difficulty:** hard.

## 6. Live updates

- **Today:** some pages ask the server again every 10 seconds and others load once.
- **Goal:** new activity and alerts are pushed over WebSockets, with login checks,
  reconnecting, and polling as a fallback.
- **Skills:** FastAPI, WebSockets, React. **Difficulty:** hard.

## 7. Notifications

- **Today:** alerts only appear in the dashboard, and the notification settings
  are not saved.
- **Goal:** opt-in email or SMS for serious alerts, with rate limits, quiet hours
  and a test mode that sends nothing.
- **Skills:** Python, third-party APIs. **Difficulty:** medium.

## 8. Privacy controls for AI explanations

- **Today:** with Gemini enabled, activity levels and a description of the anomaly
  are sent to Google. The app does not say so or let users choose.
- **Goal:** clear wording in the app, a per-resident switch, the least data
  possible, and a record of what was sent.
- **Skills:** Python, React, privacy. **Difficulty:** medium.

---

## Also being considered

A mobile app, smart home integration, and support for several care facilities.
These depend on most of the projects above.
