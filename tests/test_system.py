from fastapi.testclient import TestClient
from api.main import app

client=TestClient(app)
def test_health_and_model():
    data=client.get("/health").json(); assert data["status"]=="healthy"; assert len(data["classes"])==6
def test_all_scenarios_real_inference():
    for scenario in ["Normal","DDoS","DoS","Brute Force","Port Scanning","Botnet"]:
        response=client.post(f"/simulation/one/{scenario}"); assert response.status_code==200
        data=response.json(); assert data["prediction"]["label"] in data["prediction"]["probabilities"]; assert data["event_id"]>0
def test_explanation_is_shap():
    data=client.post("/simulation/one/DDoS").json()["explanation"]
    assert data["method"]=="SHAP TreeExplainer"; assert data["top_features"]
def test_prevention_persists():
    event=client.post("/simulation/one/Botnet").json()
    action=client.post("/prevention/actions",json={"event_id":event["event_id"],"action":"TEMPORARY_BLOCK","target_ip":"10.0.0.9","duration_minutes":10}).json()
    assert action["simulated"] is True
    assert any(x["id"]==action["id"] for x in client.get("/prevention/actions").json()["actions"])
def test_robustness_is_measured():
    data=client.post("/robustness/evaluate",json={"scenario":"Port Scanning","samples":20,"perturbation":.3}).json()
    assert data["measured"] is True; assert 0<=data["false_negative_rate"]<=1

