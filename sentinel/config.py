import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.getenv("SENTINEL_DATA_DIR", ROOT / "data"))
MODEL_DIR = Path(os.getenv("SENTINEL_MODEL_DIR", ROOT / "models"))
DB_PATH = DATA_DIR / "sentinel.db"
MODEL_PATH = MODEL_DIR / "sentinel_rf.joblib"
REPORT_PATH = MODEL_DIR / "evaluation.json"
API_URL = os.getenv("SENTINEL_API_URL", "http://localhost:8000")
ANONYMIZE_IPS = os.getenv("SENTINEL_ANONYMIZE_IPS", "false").lower() == "true"
RETENTION_DAYS = int(os.getenv("SENTINEL_RETENTION_DAYS", "30"))
AUTO_BLOCK_SEVERITY = os.getenv("SENTINEL_AUTO_BLOCK_SEVERITY", "HIGH")
AUTO_BLOCK_CONFIDENCE = float(os.getenv("SENTINEL_AUTO_BLOCK_CONFIDENCE", "0.85"))

FEATURES = [
    "duration_ms", "fwd_packets", "bwd_packets", "fwd_bytes", "bwd_bytes",
    "packets_per_second", "bytes_per_second", "syn_count", "rst_count",
    "destination_port", "unique_ports", "failed_logins"
]
CLASSES = ["Normal", "DDoS", "DoS", "Brute Force", "Port Scanning", "Botnet"]

