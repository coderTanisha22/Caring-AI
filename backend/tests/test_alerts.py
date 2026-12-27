import pytest

from app.services import alert_service
from app.services.gemini_client import _parse_response, build_prompt, generate_explanation


def anomaly(anomaly_type="prolonged_inactivity", severity=0.91):
    return {
        "anomaly_type": anomaly_type,
        "expected_pattern": "moderate daytime movement",
        "observed_behavior": "very low movement",
        "severity": severity,
        "confidence": 0.9,
    }


@pytest.fixture
def detected(monkeypatch):
    """Choose what detection finds, instead of relying on random simulator data"""

    def set_anomalies(*anomalies):
        monkeypatch.setattr(alert_service, "detect_anomalies", lambda events: list(anomalies))

    return set_anomalies


def test_normal_dashboard(detected):
    detected()
    data = alert_service.get_dashboard_data("caregiver")
    assert data["status"] == "normal"
    assert data["alerts"] == []
    assert len(data["activity"]) == 7
    assert data["explanation"]["summary"]


def test_dashboard_with_an_alert(detected):
    detected(anomaly())
    data = alert_service.get_dashboard_data("caregiver")
    assert data["status"] == "alert"
    assert data["alerts"][0]["type"] == "prolonged_inactivity"
    assert data["explanation"]["summary"] == data["alerts"][0]["summary"]


def test_single_alert_gets_a_follow_up(detected):
    detected(anomaly())
    alerts = alert_service.get_alerts_data()
    assert [a["type"] for a in alerts] == ["prolonged_inactivity", "follow_up_review"]


def test_two_alerts_get_no_follow_up(detected):
    detected(anomaly(), anomaly("activity_variability"))
    types = [a["type"] for a in alert_service.get_alerts_data()]
    assert types == ["prolonged_inactivity", "activity_variability"]


@pytest.mark.parametrize(
    "score, label", [(0.85, "high"), (0.84, "medium"), (0.7, "medium"), (0.69, "low")]
)
def test_severity_labels(detected, score, label):
    detected(anomaly(severity=score))
    assert alert_service.get_alerts_data()[0]["severity"] == label


@pytest.mark.parametrize("action", ["approve", "reject"])
def test_resolved_alert_disappears(detected, action):
    detected(anomaly(), anomaly("activity_variability"))
    first = alert_service.get_alerts_data()[0]
    alert_service.resolve_alert(first["id"], action)
    assert first["id"] not in [a["id"] for a in alert_service.get_alerts_data()]


def test_each_role_gets_its_own_explanation():
    texts = {generate_explanation(anomaly(), role)["explanation"] for role in ("caregiver", "supervisor", "family")}
    assert len(texts) == 3


def test_prompt_forbids_diagnosis_and_names_the_role():
    prompt = build_prompt(anomaly(), "family")
    assert "Do not diagnose" in prompt
    assert "Audience role: family" in prompt


def test_gemini_reply_parsing():
    assert _parse_response("Summary: Quiet\nExplanation: Less movement") == {
        "summary": "Quiet",
        "explanation": "Less movement",
    }
    assert _parse_response("something else") is None
    assert _parse_response("") is None
