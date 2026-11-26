# Testing Results, Limitations, and Future Scope

Automated tests verify health/model load, inference for all six classes, actual SHAP output, prevention persistence, and measured robustness. Docker verification checks API and dashboard health, persistence after restart, and representative workflows. Record the final local run in `VERIFICATION.md`.

Limitations: synthetic training data, no raw packet capture, no real enforcement, demo-only role boundary, single-node SQLite, polling-based UI, and no calibrated production thresholds. Future work includes licensed CICIDS training, time/host-aware splitting, probability calibration, institutional SSO/RBAC, signed audit export, message streaming, drift detection, and controlled firewall integration with rollback.

