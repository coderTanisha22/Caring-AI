# Caring-AI: Intelligent Care Monitoring System

[![Tests](https://github.com/coderTanisha22/Caring-AI/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/coderTanisha22/Caring-AI/actions/workflows/tests.yml)
[![CodeQL](https://github.com/coderTanisha22/Caring-AI/actions/workflows/codeql.yml/badge.svg?branch=main)](https://github.com/coderTanisha22/Caring-AI/actions/workflows/codeql.yml)
[![Status](https://img.shields.io/badge/status-working%20prototype-yellow)](#-project-status)
[![License](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11%2B-blue)](https://www.python.org/)
[![React](https://img.shields.io/badge/react-18-blue)](https://react.dev/)
[![Docker](https://img.shields.io/badge/docker-ready-blue)](docker/Dockerfile)

An **AI-powered elderly care monitoring system** prototype that detects behavioral anomalies in simulated activity data and explains them intelligently to caregivers, supervisors, and family members.

🌐 **Live Demo:** https://ai-fellows-project.onrender.com  
📦 **GitHub:** https://github.com/coderTanisha22/Caring-AI  
⚡ **Tech Stack:** FastAPI • React • SQLite • Gemini AI • Docker

> ⚠️ **This is a prototype, not a medical device.** It uses simulated data. Do not use it
> to monitor a real person, and do not enter real personal or health data.

### Quick Open

[Open the live demo now](https://ai-fellows-project.onrender.com) — best viewed on desktop.

---

## 🎯 The Problem & Solution

**Challenge:** How do caregivers detect early warning signs when they can't be present 24/7?

**Solution:** Caring-AI monitors activity patterns and explains anomalies differently for each role. For example, when movement drops:

- **Caregiver:** "The system has noticed a change in recent activity: movement has dropped below the recent usual level. This differs from the usual pattern of…"
- **Supervisor:** "Recent activity suggests a behavioral deviation: movement has dropped below the recent usual level. This is outside the expected pattern of…"
- **Family:** "The system noticed a change in recent activity compared with the usual routine. It may be worth taking a quick look."

These are the built-in explanations. With Gemini enabled, the wording is generated.
The family dashboard does not show alerts yet (see [Known Limitations](#-known-limitations)).

**Same data. Different explanation. Maximum impact.**

---

## ✨ What You Get

### ✅ Implemented Features
- **Activity Monitoring** - Built-in simulator, plus an API for sending your own events
- **4-Type Anomaly Detection**
  - Prolonged inactivity (very little movement, outside the night)
  - Pattern changes (sudden drops/spikes)
  - Erratic behavior (quick swings between low and high)
  - Missing routines (no expected morning or evening activity)
- **AI-Powered Explanations** - Gemini API with intelligent fallback
- **Role-Based Dashboard** - Different UI for caregiver/supervisor/family
- **Alert Management** - Approve or reject alerts
- **User Authentication** - Login system with demo accounts
- **4 Dashboard Pages**
  - Dashboard (main view)
  - Alerts (alert list)
  - Activity (charts)
  - Settings (layout only, changes are not saved)
- **Docker** - One image with the backend and the built frontend

### 🔐 Security & Quality
- Login required for all activity, alert, ingest and simulator routes
- The role comes from the logged-in user. Family members cannot act on alerts, and only supervisors can create demo alerts
- Signed login tokens that expire after 24 hours, and hashed passwords
- Input validation and a restricted CORS list
- Health check endpoint
- Automated tests, CodeQL and Dependabot

### 🚧 Not Connected Yet
- **Saved data** - The database tables are created, but activity and alerts are kept in memory and lost on restart
- **Database migrations** - None yet; tables are created when the app starts

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+ (22 recommended)
- Docker (optional)
- Git

### Option 1: Local Development (5 min)

```bash
# Clone and setup
git clone https://github.com/coderTanisha22/Caring-AI.git
cd Caring-AI

# Backend
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Frontend
cd frontend
npm install
cd ..

# Start backend
python backend/main.py
# API docs: http://localhost:8000/docs

# Start frontend (new terminal)
cd frontend
npm run dev
# Browser: http://localhost:8080
```

### Option 2: Docker (3 min)

```bash
docker compose -f docker/docker-compose.yml up --build
# Browser: http://localhost:8001
```

### Option 3: Live Demo (Now!)

🌐 **https://ai-fellows-project.onrender.com**

**Demo Accounts:**

| Email | Role | Password |
|-------|------|----------|
| sarah@example.com | Caregiver | password123 |
| michael@example.com | Supervisor | password123 |
| emily@example.com | Family | password123 |

---

## 📚 API Endpoints

Every route needs a login token, except login, logout, health and Gemini status. The role
comes from the token. Interactive docs are at `/docs` on a running backend.

### Authentication
```
POST   /auth/login              Login with email/password
GET    /auth/current-user       Get authenticated user
POST   /auth/logout             Logout current user
```

### Activity & Monitoring
```
GET    /activity                         Get activity timeline
GET    /alerts                           Get alerts
GET    /insight                          Get AI insight
GET    /dashboard                        Get full dashboard
POST   /alerts/action                    Approve, reject or snooze an alert
POST   /alerts/demo/seed                 Create a demo alert (supervisor)
POST   /ingest/activity                  Send an activity event
GET    /ingest/batch                     Example batch format and size limit
POST   /ingest/batch                     Send a batch of activity events
```

`POST /ingest/batch` uses a single `resident_id` and an `activities` array of 1 to 100 events.
Each event uses the same fields and limits as a single event, with `resident_id` supplied once for
the batch. The response gives an `accepted` count and a `rejected` list with each rejected event's
zero-based `index` and `reason`. Valid events are accepted even when another event is rejected.

### Simulator Control
```
POST   /simulate/start                   Start simulator
POST   /simulate/stop                    Stop simulator
GET    /simulate/status                  Get simulator status
```

### Health & Status
```
GET    /health                           Health check
GET    /gemini/status                    Gemini AI status
```

---

## 🏗️ Architecture

### Backend Structure
```
backend/
├── main.py                         # Entry point
└── app/
    ├── main.py                     # FastAPI setup + CORS
    ├── api/router.py               # 16 API endpoints
    ├── services/
    │   ├── simulator.py            # IoT event simulation
    │   ├── anamoly.py              # 4-type anomaly detection
    │   ├── alert_service.py        # Alerts and actions
    │   ├── gemini_client.py        # AI explanations
    │   ├── auth_service.py         # User authentication
    │   ├── persistence.py          # Database helpers (not used yet)
    │   └── behaviour.py            # Activity profiles
    └── db/
        └── database.py             # SQLAlchemy models (6 tables)
```

### Frontend Structure
```
frontend/src/
├── pages/
│   ├── Index.tsx                   # Dashboard
│   ├── Alerts.tsx                  # Alerts management
│   ├── Activity.tsx                # Activity analytics
│   ├── Login.tsx                   # Login and demo accounts
│   └── Settings.tsx                # Configuration
├── components/
│   ├── dashboard/                  # Dashboard widgets
│   └── layout/                     # App shell
└── contexts/
    └── RoleContext.tsx             # User + role management
```

### Data Flow
```
IoT Simulator → Activity Events → Anomaly Detection → 
Alerts Generated → Role-Based Explanation → API Response → 
Frontend Display
```

---

## 🗄️ Database Schema

6 SQLAlchemy models. They are linked by ID only, without foreign keys:
- `User` - Multi-role user management
- `Resident` - Person being monitored
- `Activity` - Raw activity events
- `Anomaly` - Detected anomalies
- `Alert` - Generated alerts
- `AlertAction` - User actions on alerts

**Note:** The tables are created in SQLite when the app starts, but nothing is saved to them yet.
Demo users come from `backend/users.json`.

---

## 🔧 Configuration

Every setting is optional. To change one, copy the example file and edit it:

```bash
cp .env.example .env
```

| Variable | Default | Purpose |
|----------|---------|---------|
| `PORT` | `8000` | Backend port |
| `AUTH_SECRET_KEY` | temporary key | Signs login tokens. Set a long random value when deploying |
| `FRONTEND_URL` | empty | Extra website allowed to call the API |
| `DATABASE_URL` | `sqlite:///./caring_ai.db` | Database location |
| `GEMINI_ENABLED` | `false` | Use Gemini for explanations |
| `GEMINI_API_KEY` | empty | Your Gemini key |
| `GEMINI_MODEL` | `gemini-2.5-flash` | Gemini model |
| `GEMINI_TIMEOUT_SECONDS` | `6` | How long to wait for Gemini |

With Gemini enabled, activity levels and a description of the anomaly are sent to Google.

---

## 📊 Project Status

| Component | Status | Implementation |
|-----------|--------|-----------------|
| Backend API | ✅ Working | 16 endpoints, validation, error handling |
| Frontend UI | 🟡 Partly | Dashboard works; some Alerts, Activity and Settings content is placeholder |
| Database | 🟡 Partly | SQLite with 6 models; not used for activity or alerts yet |
| Auth System | ✅ Working | Login, signed tokens, demo accounts |
| Anomaly Detection | ✅ Working | 4 rule-based checks |
| AI Explanations | ✅ Working | Gemini + built-in fallback |
| Docker | ✅ Working | Dockerfile + Compose |
| Deployment | ✅ Live | https://ai-fellows-project.onrender.com |

**Overall: working prototype**

---

## 🚢 Deployment

### Live on Render
**https://ai-fellows-project.onrender.com** (Auto-deployed from GitHub)

### Deploy Your Own

**Option 1: Render (Recommended)**
1. Connect GitHub repo
2. Set env vars in the Render dashboard, including `AUTH_SECRET_KEY`
3. Deploy (auto on push)

**Option 2: Docker Locally**
```bash
docker build -f docker/Dockerfile -t caring-ai .
docker run -p 8000:8000 caring-ai
```

**Option 3: Traditional Server**
```bash
# Pull code
git clone https://github.com/coderTanisha22/Caring-AI.git
cd Caring-AI

# Setup Python
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Build frontend
cd frontend
npm install && npm run build
cd ..

# Run
python backend/main.py
```

---

## 🧪 Testing

### Automated Tests
```bash
pip install -r requirements-dev.txt
pytest

cd frontend
npm run lint
npm test
```

No API key or network access is needed.

### Manual API Tests
```bash
# Health check
curl http://localhost:8000/health

# Log in and keep the token (every activity, alert and simulator route needs it)
TOKEN=$(curl -s -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"sarah@example.com","password":"password123"}' \
  | python3 -c 'import json,sys; print(json.load(sys.stdin)["token"])')

# Get activity
curl http://localhost:8000/activity -H "Authorization: Bearer $TOKEN"

# Get alerts
curl http://localhost:8000/alerts -H "Authorization: Bearer $TOKEN"
```

### Local Docker Testing
```bash
docker compose -f docker/docker-compose.yml up
curl http://localhost:8001/health
```

---

## 🛠️ Development

### Add New Anomaly Type
1. Edit `backend/app/services/anamoly.py`
2. Add its ID and title in `backend/app/services/alert_service.py`
3. Add its summary in `backend/app/services/gemini_client.py`
4. Add tests in `backend/tests/test_anomaly.py`

### Customize Alert Rules
Edit `backend/app/services/alert_service.py`. Every role currently gets the same alerts, with different explanations

### Extend Frontend
Add new pages in `frontend/src/pages/` and route in `frontend/src/App.tsx`

---

## 📈 Performance

Not measured yet. By design:

- Simulator: one event every 1–2 seconds
- Backend: keeps the latest 180 events in memory
- Frontend: dashboard status and the Alerts page refresh every 10 seconds

---

## 🐛 Known Limitations

1. **Simulated Data** - No real sensors are connected
2. **Nothing Is Saved** - Activity and handled alerts are lost on restart
3. **Single Resident** - All events share one activity window
4. **Family Page** - Always says everything looks normal, even during an alert
5. **Placeholder Content** - The activity timeline, location visits, activity breakdown and Settings page are not real data
6. **Alerts Page** - Its default filter hides current alerts; the dashboard shows them
7. **Page Refresh** - Refreshing `/alerts` or `/activity` shows JSON, because the API uses the same paths
8. **UTC Only** - The expected routine follows UTC, not local time
9. **No SMS/Email** - Alerts only appear in the app

---

## 🚀 Future Roadmap

Details are in the [roadmap](docs/ROADMAP.md).

- [ ] Multi-resident support
- [ ] Real-time SMS/email alerts
- [ ] Mobile app (React Native)
- [ ] Advanced ML models
- [ ] Smart home integration
- [ ] Historical analytics
- [ ] Multi-facility management
- [ ] HIPAA compliance layer

---

## 📄 Tech Stack

**Backend**
- FastAPI
- SQLAlchemy 2
- Python 3.11+
- Google Gemini API (optional)

**Frontend**
- React 18
- Vite 5
- TailwindCSS
- TypeScript
- Shadcn/UI components

**DevOps**
- Docker & Docker Compose
- Render.com (hosting)
- GitHub (version control)

---

## 🧑‍💻 Contributing

Contributions are welcome, including through Social Winter of Code (SWoC). You don't need an
API key to get started.

1. Read [CONTRIBUTING.md](CONTRIBUTING.md)
2. Pick an issue, such as a [`good first issue`](https://github.com/coderTanisha22/Caring-AI/labels/good%20first%20issue)
3. Comment with a short plan and wait to be assigned

Please follow the [Code of Conduct](CODE_OF_CONDUCT.md), and report security problems
[privately](SECURITY.md).

---

## 🤝 Support

- 📧 Issues: [GitHub Issues](https://github.com/coderTanisha22/Caring-AI/issues)
- 💬 Questions: [GitHub Discussions](https://github.com/coderTanisha22/Caring-AI/discussions)
- 📖 More: [SUPPORT.md](SUPPORT.md)

---

## 🎓 About This Project

**Built for:** AI Fellows Program  
**Purpose:** Demonstrate intelligent elder care through pattern recognition + role-aware AI explanations  
**Key Innovation:** Same anomaly data, different explanations per stakeholder role

**Status:** Working prototype using simulated data. Not a medical device.

**License:** [MIT](LICENSE)

---

## 📊 What's Implemented

✅ **Backend:**
- FastAPI with 16 endpoints
- Activity simulation and event ingestion
- 4-type anomaly detection
- Role-based explanations and permissions
- Login with signed, expiring tokens
- Gemini AI integration with fallback
- SQLAlchemy models (6), not connected yet

✅ **Frontend:**
- 4 pages (Dashboard, Alerts, Activity, Settings)
- Role-aware UI rendering
- Data polling (10s)
- Charts and analytics (Recharts)
- User authentication flow

✅ **DevOps:**
- Multi-stage Dockerfile
- Docker Compose
- Deployment on Render, updated from GitHub
- GitHub Actions tests and CodeQL
- Health checks

---

**Ready to use? Start with [Quick Start](#-quick-start) above!**

Made with ❤️ for elder care.


