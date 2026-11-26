# Adversarial Attacks and Mitigation

The robustness lab modifies offline threat samples by reducing high-signal rate, flag, port-breadth, and login-failure features. It measures original detection, modified detection, mean confidence, and false-negative rate over a user-selected sample count. The mitigation measurement counts classifier detection, Isolation Forest anomaly detection, or rejection by input validation. Results are computed per run and are never hardcoded.

This is sensitivity testing, not a claim of formal adversarial robustness. Future work should add constrained evasion attacks, adversarial retraining, drift monitoring, and separate red-team evaluation.

