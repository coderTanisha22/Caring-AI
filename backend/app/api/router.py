from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field, ValidationError
from typing import Optional
from datetime import datetime, timedelta, timezone

from ..services.alert_service import (
    get_alerts_data,
    get_dashboard_data,
    get_simulation_status,
    resolve_alert,
    seed_demo_alert,
)
from ..services.gemini_client import get_gemini_runtime_status
from ..services.simulator import simulator
from ..services.auth_service import (
    authenticate_user,
    generate_session_token,
    validate_session_token,
)

router = APIRouter()
bearer_scheme = HTTPBearer(auto_error=False)

# How far ahead of our clock a sensor timestamp may be. Detection treats the
# newest event as "now", so a far-future event would hide all the real ones.
MAX_CLOCK_SKEW = timedelta(minutes=5)
MAX_BATCH_ACTIVITIES = 100

# ============ VALIDATION MODELS ============

class AlertActionRequest(BaseModel):
    alert_id: int = Field(..., description="ID of the alert to act on")
    action: str = Field(..., pattern="^(approve|reject|snooze)$", description="Action to take on alert")


class ActivityIngestionRequest(BaseModel):
    resident_id: str = Field(..., description="ID of the resident")
    activity_level: float = Field(..., ge=0, le=100, description="Activity level 0-100")
    location: Optional[str] = Field(None, description="Location of activity")
    activity_type: Optional[str] = Field(None, description="Type of activity")
    timestamp: Optional[datetime] = None


class BatchIngestionRequest(BaseModel):
    resident_id: str = Field(..., min_length=1)
    activities: list[object] = Field(..., min_length=1, max_length=MAX_BATCH_ACTIVITIES)


class InsightRequest(BaseModel):
    resident_id: Optional[str] = None
    days_back: int = Field(default=1, ge=1, le=30)


# ============ AUTH MODELS ============

class LoginRequest(BaseModel):
    email: str = Field(..., description="User email")
    password: str = Field(..., description="User password")


class LoginResponse(BaseModel):
    token: str
    user: dict


# ============ ROUTES ============

def validate_role(role: str) -> str:
    """Validate and normalize role parameter"""
    valid_roles = {"caregiver", "supervisor", "family"}
    role = role.lower()
    if role not in valid_roles:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid role. Must be one of: {valid_roles}"
        )
    return role


def require_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
) -> dict:
    """Return the logged-in user, or fail with 401"""
    user = validate_session_token(credentials.credentials) if credentials else None
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Missing, invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


def current_role(
    user: dict = Depends(require_user),
    role: Optional[str] = Query(None, description="Optional; must match the logged-in user's role"),
) -> str:
    """Return the logged-in user's role. The query parameter can never change it."""
    if role is not None and validate_role(role) != user["role"]:
        raise HTTPException(status_code=403, detail="You can only view data for your own role")
    return user["role"]


# ============ AUTH ENDPOINTS ============

@router.post("/auth/login")
def login(request: LoginRequest):
    """Authenticate user and return session token"""
    user = authenticate_user(request.email, request.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return {"token": generate_session_token(user["id"]), "user": user}


@router.get("/auth/current-user")
def get_current_user(user: dict = Depends(require_user)):
    """Get current authenticated user"""
    return user


@router.post("/auth/logout")
def logout():
    """Logout current user"""
    return {"success": True, "message": "Logged out successfully"}


@router.get("/activity")
def get_activity(role: str = Depends(current_role)):
    """Get activity timeline and status for a user role"""
    data = get_dashboard_data(role=role)
    return {
        "timeline": data["activity"],
        "status": data["status"]
    }


@router.get("/alerts")
def get_alerts(role: str = Depends(current_role)):
    """Get alerts filtered by user role"""
    alerts = get_alerts_data(role=role)
    return [
        {
            "id": alert["id"],
            "title": alert["title"],
            "time": alert["time"],
            "severity": alert["severity"],
            "confidence": alert["confidence"],
            "type": alert["type"],
            "summary": alert["summary"],
            "explanation": alert["explanation"],
            "status": alert["status"],
        }
        for alert in alerts
    ]


@router.get("/insight")
def get_insight(role: str = Depends(current_role)):
    """Get AI-generated insight about recent activity"""
    data = get_dashboard_data(role=role)
    explanation = data.get("explanation")

    if isinstance(explanation, dict):
        return {
            "summary": explanation.get("summary", explanation.get("explanation", "No issues detected")),
            "confidence": explanation.get("confidence", 0.85),
        }

    return {
        "summary": "Recent activity appears to be within the expected routine, with no notable behavioral changes detected in the latest monitoring window.",
        "confidence": 0.85
    }


@router.get("/dashboard")
def get_dashboard(role: str = Depends(current_role)):
    """Get complete dashboard data for a user role"""
    return get_dashboard_data(role=role)


@router.post("/alerts/action")
def handle_alert_action(payload: AlertActionRequest, role: str = Depends(current_role)):
    """Handle alert action (approve/reject/snooze)"""
    if role == "family":
        raise HTTPException(status_code=403, detail="Family members cannot act on alerts")
    return resolve_alert(payload.alert_id, payload.action)


@router.post("/alerts/demo/seed")
def create_demo_alert(role: str = Depends(current_role)):
    """Create a demo alert (supervisor only)"""
    if role != "supervisor":
        raise HTTPException(
            status_code=403,
            detail="Only supervisors can create demo alerts"
        )
    
    alert = seed_demo_alert(role=role)
    return {
        "id": alert["id"],
        "title": alert["title"],
        "time": alert["time"],
        "severity": alert["severity"],
        "confidence": alert["confidence"],
        "type": alert["type"],
        "summary": alert["summary"],
        "explanation": alert["explanation"],
        "status": alert["status"],
    }


@router.post("/ingest/activity", dependencies=[Depends(require_user)])
def ingest_activity(data: ActivityIngestionRequest):
    """Ingest real activity data from IoT sensors or external sources"""
    timestamp = record_activity(data)
    return {
        "success": True,
        "message": "Activity data ingested successfully",
        "resident_id": data.resident_id,
        "timestamp": timestamp,
    }


def record_activity(data: ActivityIngestionRequest) -> datetime:
    if not data.resident_id:
        raise HTTPException(status_code=400, detail="resident_id is required")

    now = datetime.now(timezone.utc)
    timestamp = data.timestamp or now
    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=timezone.utc)
    if timestamp > now + MAX_CLOCK_SKEW:
        raise HTTPException(status_code=400, detail="timestamp is in the future")

    # Kept in memory only, alongside the simulator's own events
    simulator.add_activity_event({
        "resident_id": data.resident_id,
        "activity_level": data.activity_level,
        "location": data.location or "unknown",
        "activity_type": data.activity_type or "movement",
        "timestamp": timestamp,
    })

    return timestamp


@router.post("/ingest/batch", dependencies=[Depends(require_user)])
def ingest_batch(data: BatchIngestionRequest):
    """Record valid events and report the zero-based indexes of rejected entries."""
    rejected = []
    for index, item in enumerate(data.activities):
        if not isinstance(item, dict):
            rejected.append({"index": index, "reason": "activity must be an object"})
            continue

        try:
            activity = ActivityIngestionRequest.model_validate({**item, "resident_id": data.resident_id})
            record_activity(activity)
        except ValidationError as exc:
            errors = exc.errors(include_input=False, include_url=False, include_context=False)
            reason = "; ".join(f"{'.'.join(map(str, error['loc']))}: {error['msg']}" for error in errors)
            rejected.append({"index": index, "reason": reason})
        except HTTPException as exc:
            rejected.append({"index": index, "reason": exc.detail})

    return {"accepted": len(data.activities) - len(rejected), "rejected": rejected}


@router.get("/ingest/batch", dependencies=[Depends(require_user)])
def get_ingest_batch_template():
    """Get template for batch ingestion"""
    return {
        "description": "Template for batch activity ingestion",
        "max_activities": MAX_BATCH_ACTIVITIES,
        "template": {
            "resident_id": "resident_123",
            "activities": [
                {
                    "activity_level": 45.5,
                    "location": "bedroom",
                    "activity_type": "sleep",
                    "timestamp": datetime.now(timezone.utc).isoformat()
                }
            ]
        },
        "endpoint": "/ingest/batch",
        "method": "POST"
    }


@router.post("/simulate/start", dependencies=[Depends(require_user)])
async def start_simulation():
    """Start the activity simulator"""
    return await simulator.start()


@router.post("/simulate/stop", dependencies=[Depends(require_user)])
async def stop_simulation():
    """Stop the activity simulator"""
    return await simulator.stop()


@router.get("/health")
def health_check():
    """Health check endpoint"""
    sim_status = simulator.status()
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow(),
        "simulator_running": sim_status.get("running", False)
    }


@router.get("/simulate/status", dependencies=[Depends(require_user)])
def simulation_status():
    return get_simulation_status()


@router.get("/gemini/status")
def gemini_status():
    return get_gemini_runtime_status()
