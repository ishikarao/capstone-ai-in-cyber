# Verification Record

Verified on 2026-11-27 (Asia/Calcutta).

## Automated tests

- Command: `python -m pytest -q`
- Result: **5 passed**
- Covered: model health, six-class inference, SHAP TreeExplainer output, prevention persistence, and measured robustness.

## Measured model report

- Model: Random Forest `1.0.0-demo`
- Dataset: reproducible synthetic flow demo dataset
- Split: 3,150 training / 1,050 held-out test records, stratified, seed 42
- Held-out result: accuracy 1.0000, macro precision 1.0000, macro recall 1.0000, macro F1 1.0000, false-positive rate 0.0000
- Interpretation: profiles are intentionally separable; these figures validate pipeline wiring only and are not evidence of real-network performance.

## Docker and live checks

- `docker compose up --build -d`: succeeded
- Backend container: healthy at `http://localhost:8000`
- Dashboard container: healthy at `http://localhost:8501`
- API documentation: HTTP 200
- Dashboard health endpoint: HTTP 200
- Normal, DDoS, DoS, Brute Force, Port Scanning, Botnet: HTTP 200 and expected model class in the controlled samples
- All six individual explanations: actual `SHAP TreeExplainer`
- Robustness evaluation: HTTP 200 and `measured=true`
- Simulated prevention action: stored successfully
- Persistence: event count was 7 before backend restart and 7 after restart
- Final container state: backend healthy; dashboard healthy

