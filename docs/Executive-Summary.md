# Executive Summary

Sentinel AI is an offline-safe Security Operations Centre demonstration. It converts simulated network-flow records into validated feature vectors, classifies them with a persisted multiclass Random Forest, explains individual decisions with SHAP, stores alerts in SQLite, and records simulated response actions behind approval controls. FastAPI owns system state and Streamlit presents ten operational views. Docker Compose makes the demonstration repeatable on another computer.

The included synthetic dataset exists for portability, not to substantiate real-world efficacy. Every displayed score is generated from its held-out split and carries that qualification.

