# ML vs Deep Learning Benchmark

This benchmark compares Random Forest, XGBoost, MLP, and a small 1D-CNN on the
project's reproducible synthetic network-flow dataset. It keeps one fixed,
stratified 80/20 split and fits preprocessing on the training set only. The
default evaluation applies deterministic measurement noise, service drift, and
partial behavior overlap to held-out rows only. This avoids presenting an easy
same-distribution random split as realistic performance.

Run from the repository root:

```powershell
pip install -r benchmarks/requirements.txt
python benchmarks/compare_models.py
```

The original in-distribution random holdout can be reproduced for diagnosis:

```powershell
python benchmarks/compare_models.py --evaluation iid --output benchmarks/output-iid
```

Outputs are written to `benchmarks/output/`. These figures are for the synthetic
demo dataset only and must not be presented as real-world or enterprise results.
