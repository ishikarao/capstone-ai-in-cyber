# ML vs Deep Learning Benchmark

This benchmark compares Random Forest, XGBoost, MLP, and a small 1D-CNN on the
project's reproducible synthetic network-flow dataset. It keeps one fixed,
stratified 80/20 split and fits preprocessing on the training set only.

Run from the repository root:

```powershell
pip install -r benchmarks/requirements.txt
python benchmarks/compare_models.py
```

Outputs are written to `benchmarks/output/`. These figures are for the synthetic
demo dataset only and must not be presented as real-world or enterprise results.
