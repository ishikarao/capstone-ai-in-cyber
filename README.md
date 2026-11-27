# Sentinel AI

Sentinel AI is a Dockerized, offline-safe university capstone demonstrating AI-assisted network-flow threat detection, explainability, alerting, and simulated prevention. It classifies **Normal, DDoS, DoS, Brute Force, Port Scanning, and Botnet** flows with a persisted Random Forest model.

> Educational scope: the included model is trained on a reproducible, clearly labelled synthetic flow dataset. Its measured metrics describe that demo dataset only and must not be presented as enterprise or CICIDS2017 performance. Simulations produce feature records; they do not send packets. Prevention actions are database records; they do not alter a firewall.

## Start with Docker

Requirements: Docker Desktop and Git.

```powershell
docker compose up --build -d
```

- Dashboard: http://localhost:8501
- API documentation: http://localhost:8000/docs
- Health: http://localhost:8000/health

Windows users can double-click `start.bat`; use `stop.bat` to stop services. Data and model volumes persist across restarts.

## Capabilities

- Live isolated simulation with start, pause, resume, stop, and finite event runs
- Connected SOC overview, event timeline, alerts, search, filters, and CSV export
- Actual Random Forest inference and actual SHAP TreeExplainer contributions
- Temporary/permanent block, reject, acknowledge, and unblock simulations
- Approval gate for high-impact actions and audit logging
- Measured offline adversarial feature-reduction test with anomaly-based mitigation
- Configurable IP anonymization, retention, and auto-response threshold
- Reproducible held-out evaluation, confusion matrix, per-class metrics, and feature importance
- Reproducible Random Forest, XGBoost, MLP, and 1D-CNN benchmark with comparison charts

## Local development

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python -m sentinel.training
.venv\Scripts\python -m pytest -q
```

Run API: `uvicorn api.main:app --reload`. Run dashboard: `streamlit run dashboard/app.py`.

## Architecture

```mermaid
flowchart LR
  S[Offline simulator or replay] --> V[Validation and feature vector]
  V --> M[Random Forest]
  M --> X[SHAP explanation]
  M --> A[Severity and alert]
  A --> P[Simulated prevention and approval]
  A --> D[(SQLite)]
  D --> F[FastAPI]
  F --> U[Streamlit SOC]
```

See [docs](docs/README.md), [API guide](docs/API.md), and [third-party notices](THIRD_PARTY_NOTICES.md).
The measured [ML vs deep learning benchmark](docs/ML_VS_DL_BENCHMARK.md) includes its Python pipeline and generated results.

## Configuration

Copy `.env.example` to `.env` if desired. No credentials are required. Never commit `.env`.

## Tests

`pytest -q` covers model readiness, all six classifications, SHAP, prevention persistence, and robustness evaluation. Evaluation figures are regenerated in `models/evaluation.json` from a stratified held-out set.

## Licence

Original Sentinel AI code is provided under the MIT Licence. Dependencies and optional datasets retain their own licences; see notices.
