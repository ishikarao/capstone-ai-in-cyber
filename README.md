# 🚀 AI-Powered Real-Time Network Intrusion Detection System (NIDS)

An enterprise-ready, real-time AI-based **Network Intrusion Detection System (NIDS)** that captures live network packets, extracts 47 statistical flow features, classifies traffic using Machine Learning (Random Forest trained on CICIDS2017), explains predictions using SHAP, generates automated threat alerts, logs events in SQLite, and provides an interactive multi-page Streamlit dashboard and FastAPI REST backend.

---

## 🎯 Key Capabilities

- **⚡ Real-Time Flow Classification**: Analyzes live network streams and classifies traffic into 15 attack categories (DoS Hulk, DDoS, PortScan, FTP/SSH BruteForce, Botnet, Web Attacks, Benign).
- **📡 Live Packet Capture & Synthetic Traffic Feed**: Integrated Scapy sniffer module with a fallback **Synthetic Traffic Simulator** for demonstration across all OS environments without requiring root/admin raw socket access.
- **📊 Interactive Cybersecurity Dashboard**: Streamlit multi-page UI featuring Live Traffic Monitor, Threat Alert Banners, Interactive Plotly Visualizations, Log History & Reports with CSV export, and ML Model Performance Metrics.
- **🧠 Explainable AI (SHAP)**: Provides model transparency with top feature contribution charts for every detected intrusion.
- **⚡ FastAPI Backend**: REST API endpoints for remote flow prediction, SHAP explanations, log queries, system health, and background sniffer stream control.
- **🐳 Docker Containerization**: Multi-container setup orchestrating FastAPI, Streamlit, and SQLite using `docker-compose up`.

---

## 🏗️ Project Architecture

```text
                               Live Network / Synthetic Stream
                                              │
                                              ▼
                                 Packet Sniffer (Scapy / Generator)
                                              │
                                              ▼
                                Flow Extractor (47 CICIDS2017 Features)
                                              │
                                              ▼
                               Random Forest ML Classifier & Scaler
                                              │
                    ┌─────────────────────────┼─────────────────────────┐
                    ▼                         ▼                         ▼
               Alert Engine            SQLite Database           SHAP Explainer
             (Severity & Rules)        (Persistent Logs)       (Feature Impact)
                    │                         │                         │
                    └─────────────────────────┼─────────────────────────┘
                                              ▼
                                   FastAPI REST Backend
                                              │
                                              ▼
                                  Streamlit Multi-Page UI
```

---

## 📁 Directory Structure

```text
e:\NIDS/
│
├── models/                         # Pre-trained ML model and preprocessing artifacts
│   ├── nids_best_model_random_forest.pkl
│   ├── scaler.pkl
│   ├── label_encoder.pkl
│   ├── feature_names.pkl
│   └── preprocessing_config.pkl
│
├── predictor/                      # Inference and SHAP explainability engine
│   └── predict.py
│
├── feature_extraction/             # Flow aggregation into 47 CICIDS2017 features
│   └── flow_extractor.py
│
├── packet_capture/                 # Scapy packet sniffer & live traffic simulator
│   └── sniffer.py
│
├── utils/                          # Configuration and alert severity engine
│   ├── config.py
│   └── alert_engine.py
│
├── database/                       # SQLite database ORM & querying module
│   └── db.py
│
├── api/                            # FastAPI web server and REST endpoints
│   └── main.py
│
├── dashboard/                      # Multi-page Streamlit web dashboard
│   └── app.py
│
├── docker/                         # Docker build configuration
│   └── Dockerfile
│
├── tests/                          # Automated unit test suite
│   ├── test_predictor.py
│   ├── test_flow_extractor.py
│   ├── test_db.py
│   └── test_api.py
│
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## 🛠️ Quickstart & Local Setup

### 1. Prerequisites
- Python 3.10+
- `pip` package manager

### 2. Install Dependencies
```bash
pip install -r requirements.txt
pip install fastapi uvicorn streamlit scapy plotly
```

### 3. Launch FastAPI Backend
```bash
uvicorn api.main:app --host 127.0.0.1 --port 8000 --reload
```
Access interactive API docs at: `http://127.0.0.1:8000/docs`

### 4. Launch Streamlit Dashboard
```bash
streamlit run dashboard/app.py
```
Open browser at: `http://localhost:8501`

---

## 🐳 Docker Deployment

To launch the complete NIDS system with Docker Compose:

```bash
docker-compose up --build
```
- **FastAPI API**: `http://localhost:8000`
- **Streamlit Dashboard**: `http://localhost:8501`

---

## 📡 REST API Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | API status and metadata |
| `GET` | `/health` | System readiness & ML model status |
| `POST` | `/predict` | Classify a network flow vector & log threat alert |
| `POST` | `/explain` | Generate SHAP feature importance for a flow sample |
| `GET` | `/logs` | Fetch historical intrusion logs with filters & pagination |
| `GET` | `/statistics` | Summary metrics, attack counts, and severity breakdown |
| `GET` | `/models/benchmark` | Comparative evaluation metrics across all 4 ML models |
| `POST` | `/capture/start` | Start live background packet sniffer / simulator |
| `POST` | `/capture/stop` | Stop live packet sniffer |
| `GET` | `/capture/status` | Check sniffer status |
| `DELETE` | `/logs` | Clear historical database logs |

---

## 📊 Model Evaluation: Why Macro Metrics Matter vs. Weighted Illusion

A common pitfall in NIDS projects is evaluating models with **Weighted Average** on heavily imbalanced datasets. In the CICIDS2017 dataset, **83.1% of all traffic is BENIGN (419,297 samples)**, with common attacks (DoS Hulk, DDoS, PortScan) accounting for another 15%.

* **The Weighted Trap**: When using weighted averaging, minority attacks (Botnets, Infiltration, Web Attacks) have support weights $< 0.0001$. Even if a model (like Logistic Regression or unweighted XGBoost) scores **0.00 recall** on minority attacks, the weighted score remains an artificially high **~98-99%**.
* **The Macro Revelation**: Under **Macro Average** (which weights every attack class equally), the true model capabilities emerge:

| Model | Accuracy | Macro F1 | Weighted F1 | Macro Precision | Macro Recall | Latency | Botnet F1 | Web BruteForce F1 | Infiltration F1 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Random Forest (Champion)** | **99.83%** | **89.40%** | **99.83%** | **94.00%** | **87.00%** | **0.35 ms** | **0.84** | **0.78** | **0.73** |
| **Decision Tree** | 99.81% | 90.00% | 99.81% | 90.00% | 91.00% | 0.05 ms | 0.83 | 0.72 | 0.92 |
| **XGBoost (Unweighted)** | 99.43% | 63.00% | 99.43% | 64.00% | 63.00% | 0.42 ms | 0.04 | 0.67 | 0.00 |
| **Logistic Regression** | 97.65% | 64.00% | 97.66% | 73.00% | 63.00% | 0.08 ms | 0.03 | 0.00 | 0.25 |

### 🔍 Key Insights:
1. **Why Logistic Regression Fails on Minority Attacks**: Linear hyperplanes cannot capture multi-condition network attack boundaries (e.g., `Port == 80 AND Packets/s > 5000 AND Bwd == 0`). It scored **0.00 F1 on Web Attacks** and **0.03 F1 on Botnets**!
2. **Why Unweighted XGBoost Struggles on Extreme Imbalance**: Standard multi-class cross-entropy minimizes total loss, so gradient descent sacrifices 4 samples of SQL injection or 7 samples of Infiltration to better fit 419k Benign samples.
3. **Why Random Forest is the Champion**: Combining 100 decorrelated decision trees via bagging provides noise immunity against packet jitter, achieves the highest **Macro Precision (94.0%)**, and avoids the single-tree overfitting of Decision Trees.

---

## 🔬 Domain-Specific Feature Engineering

Rather than relying purely on raw packet counters, we engineered 5 domain-grounded network security features:

1. **Flow Asymmetry Index**: $\frac{\text{Fwd Packets} - \text{Bwd Packets}}{\text{Total Packets} + 1e-6}$
   - *Physics*: Normal web browsing is bi-directional (request/download); DoS floods and PortScans approach $+1.0$ forward dominance.
2. **Payload Density (Bytes per Packet)**: $\frac{\text{Total Fwd Length}}{\text{Total Fwd Packets} + 1e-6}$
   - *Physics*: PortScans have near 0 byte payload; DoS Hulk saturates with oversized buffers; BruteForce sends short credential strings.
3. **Packet Velocity vs Bandwidth Ratio**: $\frac{\text{Flow Packets/s} + 1}{\text{Flow Bytes/s} + 1}$
   - *Physics*: Identifies "Packet Storms" carrying zero or near-zero payload data (SYN/ACK floods).
4. **TCP Flag Density**: $\frac{\text{FIN} + \text{RST} + \text{PSH} + \text{ACK} + \text{URG}}{\text{Total Packets} + 1e-6}$
   - *Physics*: Catches abnormal flag anomalies during incomplete or aggressive handshakes (e.g. RST scans).
5. **Privileged Port Indicator**: $\mathbb{I}(\text{Dst Port} \le 1024)$
   - *Physics*: Distinguishes attacks against core daemon services (21 FTP, 22 SSH, 80 HTTP) from ephemeral client traffic.

---

## 🧪 Automated Testing

Run unit tests across all test suites:

```bash
python -m unittest discover -s tests -p "test_*.py"
```

---

## 🎓 Interview & Placement Highlights

1. **Understanding Class Imbalance & Evaluation Metrics**: Demonstrates clear mastery over why **Weighted F1** is deceptive on 83% Benign data and why **Macro F1** separates strong models (Random Forest: 89.4%) from failing linear baselines (Logistic: 64.0%).
2. **End-to-End Real-World Application**: Goes beyond offline Jupyter Notebooks to demonstrate live packet capture, feature scaling, model inference, alert generation, API endpoints, SQLite persistence, and UI monitoring.
3. **Domain Feature Engineering**: Explains network traffic physics (Flow Asymmetry, Payload Density, Flag Ratios) rather than just feeding raw columns into models.
4. **Explainable AI (XAI)**: Uses SHAP (SHapley Additive exPlanations) to prove why the ML model flagged a flow.
5. **Resilient System Design**: Features a background thread traffic simulator allowing seamless demonstration even without root network privileges.
