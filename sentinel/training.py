"""Reproducible model preparation using clearly labelled synthetic flow records.

This demo dataset is not a substitute for an enterprise validation dataset. It exists so
the offline capstone remains fully demonstrable without distributing CICIDS2017 data.
"""
from datetime import datetime, timezone
import json
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from .config import CLASSES, FEATURES, MODEL_DIR, MODEL_PATH, REPORT_PATH

RANDOM_STATE = 42

def _bounded(rng, mean, std, n, low=0):
    return np.maximum(low, rng.normal(mean, std, n))

def build_demo_dataset(samples_per_class=700):
    rng = np.random.default_rng(RANDOM_STATE)
    rows = []
    profiles = {
        "Normal": [900, 18, 22, 9000, 18000, 45, 30000, .5, .1, 443, 2, 0],
        "DDoS": [1200, 3500, 60, 900000, 12000, 3500, 900000, 1700, 8, 80, 3, 0],
        "DoS": [4500, 1400, 15, 500000, 5000, 700, 260000, 500, 15, 80, 1, 0],
        "Brute Force": [25000, 150, 120, 30000, 18000, 18, 2200, 60, 12, 22, 2, 35],
        "Port Scanning": [4000, 240, 8, 9000, 600, 95, 3500, 130, 75, 445, 80, 0],
        "Botnet": [70000, 80, 75, 70000, 65000, 5, 3500, 8, 9, 8080, 12, 2],
    }
    scales = [0.28, .30, .30, .32, .32, .35, .35, .50, .60, .12, .25, .30]
    for label, means in profiles.items():
        for _ in range(samples_per_class):
            values = []
            for i, mean in enumerate(means):
                if i == 9:
                    common = {"Normal":[53,80,443,8080],"DDoS":[80,443],"DoS":[80,443],"Brute Force":[21,22,3389],"Port Scanning":[21,22,23,25,53,80,135,139,443,445,8080],"Botnet":[443,6667,8080]}[label]
                    values.append(float(rng.choice(common)))
                else:
                    values.append(float(_bounded(rng, mean, max(1, mean*scales[i]), 1)[0]))
            rows.append(values + [label])
    return pd.DataFrame(rows, columns=FEATURES + ["label"])

def train_and_save(force=False):
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    if MODEL_PATH.exists() and REPORT_PATH.exists() and not force:
        return joblib.load(MODEL_PATH), json.loads(REPORT_PATH.read_text(encoding="utf-8"))
    df = build_demo_dataset()
    X_train, X_test, y_train, y_test = train_test_split(
        df[FEATURES], df.label, test_size=.25, random_state=RANDOM_STATE, stratify=df.label)
    model = RandomForestClassifier(n_estimators=140, max_depth=16, class_weight="balanced", n_jobs=-1, random_state=RANDOM_STATE)
    model.fit(X_train, y_train)
    anomaly = IsolationForest(n_estimators=80, contamination=.03, random_state=RANDOM_STATE).fit(X_train[y_train == "Normal"])
    predicted = model.predict(X_test)
    report = classification_report(y_test, predicted, output_dict=True, zero_division=0)
    metrics = {
        "model_version":"1.0.0-demo", "trained_at":datetime.now(timezone.utc).isoformat(),
        "dataset":"Reproducible synthetic network-flow demo dataset", "dataset_warning":"Not CICIDS2017; do not claim enterprise performance from these figures.",
        "random_state":RANDOM_STATE, "train_samples":len(X_train), "test_samples":len(X_test),
        "accuracy":accuracy_score(y_test,predicted), "macro_precision":report["macro avg"]["precision"],
        "macro_recall":report["macro avg"]["recall"], "macro_f1":report["macro avg"]["f1-score"],
        "false_positive_rate":float(((predicted != "Normal") & (y_test.to_numpy() == "Normal")).sum() / max(1,(y_test.to_numpy()=="Normal").sum())),
        "classes":list(model.classes_), "classification_report":report,
        "confusion_matrix":confusion_matrix(y_test,predicted,labels=list(model.classes_)).tolist(),
        "feature_importance":dict(sorted(zip(FEATURES,map(float,model.feature_importances_)), key=lambda x:x[1], reverse=True))
    }
    joblib.dump({"model":model,"anomaly":anomaly,"features":FEATURES,"version":"1.0.0-demo"}, MODEL_PATH)
    REPORT_PATH.write_text(json.dumps(metrics,indent=2),encoding="utf-8")
    return {"model":model,"anomaly":anomaly,"features":FEATURES,"version":"1.0.0-demo"}, metrics

if __name__ == "__main__":
    train_and_save(force=True)

