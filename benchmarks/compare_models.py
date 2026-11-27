"""Reproducible ML vs DL benchmark for the offline synthetic flow dataset."""

from __future__ import annotations

import argparse
import json
import random
import sys
import time
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import torch
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    precision_recall_fscore_support,
)
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import LabelEncoder, StandardScaler
from torch import nn
from torch.utils.data import DataLoader, TensorDataset
from xgboost import XGBClassifier

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = ROOT / "benchmarks" / "output"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sentinel.config import FEATURES  # noqa: E402
from sentinel.training import RANDOM_STATE, build_demo_dataset  # noqa: E402


class FlowCNN(nn.Module):
    def __init__(self, class_count: int) -> None:
        super().__init__()
        self.network = nn.Sequential(
            nn.Conv1d(1, 16, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.Conv1d(16, 32, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.AdaptiveAvgPool1d(1),
            nn.Flatten(),
            nn.Linear(32, class_count),
        )

    def forward(self, values: torch.Tensor) -> torch.Tensor:
        return self.network(values)


def set_seeds(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.use_deterministic_algorithms(True)


def stress_unseen_traffic(test_x: np.ndarray, test_y: np.ndarray) -> np.ndarray:
    """Apply deterministic covariate shift to held-out flows, never training rows.

    This represents noisier measurements, changing destination services, and
    partially overlapping behaviour without changing any ground-truth labels.
    """
    rng = np.random.default_rng(2026)
    stressed = test_x.copy()
    continuous = [index for index in range(stressed.shape[1]) if FEATURES[index] != "destination_port"]
    stressed[:, continuous] *= rng.lognormal(
        mean=0.0, sigma=0.35, size=(len(stressed), len(continuous))
    )

    overlap_count = int(len(stressed) * 0.30)
    overlap_rows = rng.choice(len(stressed), overlap_count, replace=False)
    donors = np.array([
        rng.choice(np.flatnonzero(test_y != test_y[row])) for row in overlap_rows
    ])
    stressed[np.ix_(overlap_rows, continuous)] = (
        0.65 * stressed[np.ix_(overlap_rows, continuous)]
        + 0.35 * test_x[np.ix_(donors, continuous)]
    )

    common_ports = np.array([21, 22, 23, 25, 53, 80, 135, 139, 443, 445, 3389, 6667, 8080])
    changed_ports = rng.random(len(stressed)) < 0.30
    port_index = FEATURES.index("destination_port")
    stressed[changed_ports, port_index] = rng.choice(common_ports, changed_ports.sum())
    return stressed


def prepare_data(evaluation: str) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, list[str], dict]:
    raw = build_demo_dataset()
    original_rows = len(raw)
    cleaned = raw.replace([np.inf, -np.inf], np.nan).dropna().drop_duplicates().reset_index(drop=True)

    encoder = LabelEncoder()
    labels = encoder.fit_transform(cleaned["label"])
    train_x, test_x, train_y, test_y = train_test_split(
        cleaned[FEATURES].astype(float).to_numpy(),
        labels,
        test_size=0.20,
        random_state=RANDOM_STATE,
        stratify=labels,
    )
    if evaluation == "stress":
        test_x = stress_unseen_traffic(test_x, test_y)
    scaler = StandardScaler().fit(train_x)
    train_x = scaler.transform(train_x).astype(np.float32)
    test_x = scaler.transform(test_x).astype(np.float32)
    details = {
        "source": "Reproducible synthetic network-flow demo dataset",
        "warning": "Not CICIDS2017; results do not establish enterprise or real-world performance.",
        "original_rows": original_rows,
        "rows_after_cleaning": len(cleaned),
        "duplicates_removed": original_rows - len(cleaned),
        "features": FEATURES,
        "label_encoding": {name: int(i) for i, name in enumerate(encoder.classes_)},
        "scaling": "StandardScaler fitted on training features only",
        "split": "80% train / 20% test, stratified",
        "evaluation": evaluation,
        "stress_test": {
            "applied_to": "held-out test features only",
            "measurement_noise": "multiplicative log-normal noise, sigma=0.35",
            "behaviour_overlap": "30% of rows blended 35% with a different class",
            "service_drift": "destination port replaced on 30% of rows",
            "labels_changed": False,
        } if evaluation == "stress" else None,
        "random_state": RANDOM_STATE,
        "train_samples": len(train_x),
        "test_samples": len(test_x),
    }
    return train_x, test_x, train_y, test_y, list(encoder.classes_), details


def fit_cnn(train_x: np.ndarray, train_y: np.ndarray, class_count: int) -> FlowCNN:
    model = FlowCNN(class_count)
    loader = DataLoader(
        TensorDataset(torch.from_numpy(train_x).unsqueeze(1), torch.from_numpy(train_y).long()),
        batch_size=128,
        shuffle=True,
        generator=torch.Generator().manual_seed(RANDOM_STATE),
    )
    optimizer = torch.optim.Adam(model.parameters(), lr=0.003)
    loss_function = nn.CrossEntropyLoss()
    model.train()
    for _ in range(35):
        for batch_x, batch_y in loader:
            optimizer.zero_grad()
            loss = loss_function(model(batch_x), batch_y)
            loss.backward()
            optimizer.step()
    return model


def evaluate(name: str, predictions: np.ndarray, actual: np.ndarray, normal_id: int, elapsed: float) -> dict:
    precision, recall, f1, _ = precision_recall_fscore_support(
        actual, predictions, average="macro", zero_division=0
    )
    normal_mask = actual == normal_id
    false_positive_rate = float(np.mean(predictions[normal_mask] != normal_id))
    return {
        "Model": name,
        "Accuracy": float(accuracy_score(actual, predictions)),
        "Precision": float(precision),
        "Recall": float(recall),
        "F1-Score": float(f1),
        "False Positive Rate": false_positive_rate,
        "Training Time (s)": elapsed,
    }


def save_figures(results: pd.DataFrame, matrices: dict[str, np.ndarray], classes: list[str], output: Path) -> None:
    sns.set_theme(style="whitegrid")
    fig, axes = plt.subplots(2, 2, figsize=(15, 12), constrained_layout=True)
    for axis, (name, matrix) in zip(axes.flat, matrices.items()):
        sns.heatmap(matrix, annot=True, fmt="d", cmap="Blues", cbar=False, ax=axis,
                    xticklabels=classes, yticklabels=classes)
        axis.set_title(name)
        axis.set_xlabel("Predicted label")
        axis.set_ylabel("Actual label")
        axis.tick_params(axis="x", rotation=35)
    fig.suptitle("Confusion Matrices - Held-Out Traffic Stress Test", fontsize=16)
    fig.savefig(output / "confusion_matrices.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    score_columns = ["Accuracy", "Precision", "Recall", "F1-Score"]
    long = results.melt(id_vars="Model", value_vars=score_columns, var_name="Metric", value_name="Score")
    fig, axes = plt.subplots(1, 3, figsize=(18, 6), constrained_layout=True)
    sns.barplot(data=long, x="Model", y="Score", hue="Metric", ax=axes[0])
    lower_bound = max(0.0, float(long["Score"].min()) - 0.08)
    axes[0].set_ylim(lower_bound, 1.01)
    axes[0].set_title("Classification Quality (Macro Average)")
    axes[0].tick_params(axis="x", rotation=20)
    axes[0].legend(loc="lower right")
    sns.barplot(data=results, x="Model", y="False Positive Rate", ax=axes[1], color="#E45756")
    axes[1].set_title("False Positive Rate (Lower is Better)")
    axes[1].tick_params(axis="x", rotation=20)
    axes[1].set_ylim(0, max(0.01, float(results["False Positive Rate"].max()) * 1.18))
    for container in axes[1].containers:
        axes[1].bar_label(container, fmt="%.3f", padding=3)
    sns.barplot(data=results, x="Model", y="Training Time (s)", ax=axes[2], color="#4C78A8")
    axes[2].set_title("Measured Training Time")
    axes[2].tick_params(axis="x", rotation=20)
    for container in axes[2].containers:
        axes[2].bar_label(container, fmt="%.2fs", padding=3)
    fig.suptitle("Machine Learning vs Deep Learning", fontsize=16)
    fig.savefig(output / "model_comparison.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def main(output: Path, evaluation: str) -> None:
    set_seeds(RANDOM_STATE)
    output.mkdir(parents=True, exist_ok=True)
    train_x, test_x, train_y, test_y, classes, preprocessing = prepare_data(evaluation)
    normal_id = classes.index("Normal")

    models = {
        "Random Forest": RandomForestClassifier(
            n_estimators=140, max_depth=16, class_weight="balanced", n_jobs=-1,
            random_state=RANDOM_STATE,
        ),
        "XGBoost": XGBClassifier(
            n_estimators=140, max_depth=6, learning_rate=0.08, subsample=0.9,
            colsample_bytree=0.9, objective="multi:softprob", eval_metric="mlogloss",
            n_jobs=-1, random_state=RANDOM_STATE,
        ),
        "MLP": MLPClassifier(
            hidden_layer_sizes=(128, 64), activation="relu", solver="adam",
            batch_size=128, learning_rate_init=0.001, max_iter=250,
            early_stopping=True, validation_fraction=0.15, n_iter_no_change=15,
            random_state=RANDOM_STATE,
        ),
    }
    metrics: list[dict] = []
    matrices: dict[str, np.ndarray] = {}
    for name, model in models.items():
        started = time.perf_counter()
        model.fit(train_x, train_y)
        elapsed = time.perf_counter() - started
        predictions = model.predict(test_x)
        metrics.append(evaluate(name, predictions, test_y, normal_id, elapsed))
        matrices[name] = confusion_matrix(test_y, predictions, labels=range(len(classes)))

    started = time.perf_counter()
    cnn = fit_cnn(train_x, train_y, len(classes))
    elapsed = time.perf_counter() - started
    cnn.eval()
    with torch.no_grad():
        predictions = cnn(torch.from_numpy(test_x).unsqueeze(1)).argmax(dim=1).numpy()
    metrics.append(evaluate("1D-CNN", predictions, test_y, normal_id, elapsed))
    matrices["1D-CNN"] = confusion_matrix(test_y, predictions, labels=range(len(classes)))

    results = pd.DataFrame(metrics)
    results.to_csv(output / "model_metrics.csv", index=False, float_format="%.6f")
    payload = {
        "dataset": preprocessing,
        "metrics_note": "Precision, recall and F1 are macro averages. FPR is normal flows predicted as attacks / all normal flows.",
        "environment": {
            "numpy": np.__version__,
            "pytorch": torch.__version__,
        },
        "results": metrics,
        "confusion_matrices": {name: matrix.tolist() for name, matrix in matrices.items()},
        "class_order": classes,
    }
    (output / "benchmark_results.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    save_figures(results, matrices, classes, output)
    print(results.to_string(index=False, float_format=lambda value: f"{value:.4f}"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument(
        "--evaluation", choices=("stress", "iid"), default="stress",
        help="stress tests unseen traffic variation; iid reproduces the easy random holdout",
    )
    args = parser.parse_args()
    main(args.output, args.evaluation)
