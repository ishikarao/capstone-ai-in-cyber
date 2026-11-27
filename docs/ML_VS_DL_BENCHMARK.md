# Machine Learning vs Deep Learning Benchmark

## Scope and preprocessing

This comparison uses the project's reproducible synthetic network-flow dataset:
4,200 rows, 12 numeric flow features, and six balanced classes. It is **not**
CICIDS2017 and does not establish real-world or enterprise performance.

The reproducible Python pipeline:

1. replaces infinite values with missing values;
2. drops missing rows and duplicate rows (none were found in this run);
3. label-encodes the six target classes;
4. creates one stratified 80/20 train-test split with random seed 42;
5. fits `StandardScaler` on the 3,360 training rows only, then transforms both
   training and 840 held-out test rows.

## Measured results

Precision, recall, and F1 are macro averages across all six classes. False
positive rate means normal flows incorrectly predicted as an attack divided by
all normal test flows. Training time was measured locally on CPU and can vary by
machine.

| Model | Accuracy | Precision | Recall | F1-Score | False Positive Rate | Training Time (s) |
|---|---:|---:|---:|---:|---:|---:|
| Random Forest | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0000 | 0.2199 |
| XGBoost | 0.9988 | 0.9988 | 0.9988 | 0.9988 | 0.0000 | 0.4146 |
| MLP | 0.9988 | 0.9988 | 0.9988 | 0.9988 | 0.0000 | 0.5686 |
| 1D-CNN | 0.9952 | 0.9953 | 0.9952 | 0.9952 | 0.0000 | 4.8213 |

![Model comparison](../benchmarks/output/model_comparison.png)

![Confusion matrices](../benchmarks/output/confusion_matrices.png)

## Conclusion

Random Forest is the best choice for this cybersecurity demo: it achieved the
highest held-out accuracy and macro F1, produced no false alarms on normal test
flows, and trained fastest. XGBoost and the MLP were close but each made one
error. The 1D-CNN made four errors and took substantially longer to train.

These near-perfect scores mainly show that the synthetic class profiles are
easy to separate; they do not prove that Random Forest will perform this well on
noisy production traffic. A defensible next evaluation would repeat the same
leakage-safe pipeline on an approved real dataset and report repeated or
cross-validated results, class imbalance, and unseen-network generalization.

## Reproduce

```powershell
pip install -r benchmarks/requirements.txt
python benchmarks/compare_models.py
```

Machine-readable results are in `benchmarks/output/benchmark_results.json` and
`benchmarks/output/model_metrics.csv`.
