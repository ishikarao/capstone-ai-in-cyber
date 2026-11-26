# System Architecture, Ingestion, and Feature Engineering

The offline simulator generates timestamped metadata and 12 numeric flow features. Input validation orders features, converts values to floats, fills missing values with zero, and bounds values to `[0, 1e9]`. Features cover duration; forward/backward packet and byte totals; packet/byte rates; SYN/RST counts; destination port; unique ports; and failed logins. They were selected to represent volume, directionality, rate, TCP behaviour, service targeting, reconnaissance breadth, and authentication failure.

The Random Forest returns class probabilities. Severity combines class and confidence. SQLite stores the event; threshold-based response may add a simulated block, with critical actions pending human approval. FastAPI exposes the state to Streamlit. No generated sample leaves the process as network traffic.

