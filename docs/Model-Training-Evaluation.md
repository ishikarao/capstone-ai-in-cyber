# AI/ML Detection, Training, Evaluation, and XAI

`sentinel/training.py` deterministically generates labelled demo profiles, then performs a stratified 75/25 split before fitting a class-balanced Random Forest. The test split is never used for fitting. The Joblib bundle includes the classifier, feature order, Isolation Forest, and version. `models/evaluation.json` is the authoritative measured report and contains accuracy, macro precision/recall/F1, false-positive rate, per-class scores, confusion matrix, feature importance, training timestamp, and sample counts.

SHAP `TreeExplainer` operates on the actual fitted forest and exact prediction vector. Contributions are signed and ranked by absolute magnitude. The stakeholder explanation identifies the measured leading feature; it is not a scenario template.

The demo data is intentionally separable and synthetic, so high scores are expected and do not establish deployment readiness. A production evaluation must train on licensed CICIDS2017 or institution-specific data, prevent host/time leakage, tune only on training folds, and retain a final untouched test set.

