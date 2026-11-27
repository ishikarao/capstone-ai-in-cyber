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
5. applies deterministic unseen-traffic variation to the 840 held-out rows only:
   log-normal measurement noise, changed services on 30% of flows, and partial
   cross-behavior overlap on 30% of flows; labels are never changed;
6. fits `StandardScaler` on the 3,360 clean training rows only, then transforms
   both training and held-out test rows.

The stress evaluation is used because the original random holdout comes from
the same six narrowly defined synthetic profiles as training. It measures
memorization of clean class templates and produces an overly optimistic result.
It remains reproducible with `--evaluation iid` for comparison.

## Measured results

Precision, recall, and F1 are macro averages across all six classes. False
positive rate means normal flows incorrectly predicted as an attack divided by
all normal test flows. Training time was measured locally on CPU and can vary by
machine.

| Model | Accuracy | Precision | Recall | F1-Score | False Positive Rate | Training Time (s) |
|---|---:|---:|---:|---:|---:|---:|
| Random Forest | 0.8714 | 0.8852 | 0.8714 | 0.8694 | 0.3071 | 0.2177 |
| XGBoost | 0.8643 | 0.8809 | 0.8643 | 0.8643 | 0.2857 | 0.3721 |
| MLP | 0.9298 | 0.9302 | 0.9298 | 0.9292 | 0.1286 | 0.4717 |
| 1D-CNN | 0.8762 | 0.8850 | 0.8762 | 0.8770 | 0.1643 | 3.5797 |

![Model comparison](../benchmarks/output/model_comparison.png)

![Confusion matrices](../benchmarks/output/confusion_matrices.png)

## Conclusion

The MLP is the best model in the unseen-traffic stress evaluation: it achieved
the highest accuracy (92.98%), macro F1 (92.92%), and lowest false-positive rate
(12.86%). Random Forest still trained fastest, but its false-positive rate rose
to 30.71%. The 1D-CNN was much slower without beating the MLP.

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

To reproduce the deliberately optimistic same-distribution split:

```powershell
python benchmarks/compare_models.py --evaluation iid --output benchmarks/output-iid
```

Machine-readable results are in `benchmarks/output/benchmark_results.json` and
`benchmarks/output/model_metrics.csv`.
