# Viva Questions and Answers

1. **Why Random Forest?** It handles nonlinear feature interactions, multiclass probabilities, modest data, and TreeSHAP explanations with low inference complexity.
2. **How is leakage prevented?** The split is stratified and occurs before fitting. Production work must additionally split by time and host.
3. **Are attacks real?** No. The system generates offline numeric records only.
4. **Is prevention real?** No. Actions are auditable simulations and never call a firewall.
5. **Why macro metrics?** They weight every class equally and expose minority-class weakness.
6. **What does SHAP show?** Signed feature contributions toward an individual model output, not causation.
7. **Why Isolation Forest?** It adds an unsupervised signal for samples unlike Normal training records.
8. **What is the largest limitation?** Synthetic model data cannot establish real-network generalization.
9. **How is privacy handled?** Optional IP hashing, retention limits, minimized fields, and audit logging.
10. **How would this become production-ready?** Use representative licensed data, calibrated validation, SSO/RBAC, secure streaming, drift monitoring, HA storage, and governed enforcement.

