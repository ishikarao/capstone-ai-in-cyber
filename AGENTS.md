# Contributor Guide

- Keep simulations offline; never add code that attacks or scans external hosts.
- Never claim performance beyond the dataset named in `models/evaluation.json`.
- Route inference, actions, and statistics through the FastAPI backend.
- Preserve train/test separation and random seeds.
- Require approval for permanent blocks and connection rejection.
- Run `pytest -q` and Docker health checks before merging.
- Do not commit `.env`, databases, packet captures, or downloaded datasets.

