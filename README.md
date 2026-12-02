# edgepulse-data-pipeline


# Project EdgePulse

An end-to-end, fault-tolerant, multi-node IoT and telemetry data engineering pipeline built on a home-lab setup using the **Medallion Architecture** (Bronze, Silver, Gold).

---

## 1. Project Charter & Architecture Blueprint

**Goal:** Build a fault-tolerant, multi-node data pipeline using the **Medallion Architecture** (Bronze, Silver, Gold) across edge devices, a dedicated ingestion server, and a processing hub.

```text
[ Edge Layer ]              [ Ingestion & Storage (Pi) ]        [ Processing & Analytics (Laptop) ]
+------------------+        +--------------------------+        +---------------------------------+
| Android (Termux) |------->| Message Broker           |        | Apache Airflow (Orchestration)  |
| NodeMCU (IoT)    |------->| (Mosquitto MQTT / Kafka) |        |                |                |
+------------------+        +------------+-------------+        |                v                |
                                         |                      | PySpark (Bronze -> Silver -> Gold)
                                         v                      |                |                |
                            +--------------------------+        |                v                |
                            | MinIO (S3 Data Lake)     |<------>| DuckDB (Local OLAP Warehouse)   |
                            | [bronze | silver | gold] |        +---------------------------------+
                            +--------------------------+
```

### Edge Layer (Data Producers)
* **Android Phone (Termux):** Python scripts streaming device telemetry (battery, network, GPS/accelerometer via `termux-api`).
* **NodeMCU:** C++/MicroPython publishing environmental or simulated IoT sensor events.

### Ingestion & Storage Layer (Raspberry Pi — Always On)
* **Message Broker:** Mosquitto (MQTT) for lightweight IoT ingestion and/or Kafka (in KRaft mode, no Zookeeper) or Redpanda for stream buffering.
* **Data Lake (Object Storage):** MinIO (S3-compatible) structured into:
  * `bronze` (raw ingested payloads)
  * `silver` (cleaned/Parquet)
  * `gold` (aggregated analytics tables)

### Processing & Analytics Layer (Laptop — On-Demand Compute)
* **Orchestration:** Apache Airflow (Dockerized).
* **Compute:** PySpark for distributed-style batch transformations.
* **Data Warehouse:** DuckDB for fast, local OLAP SQL queries.

---

## 2. Engineering Standards & Workflow

To mimic a real production environment, this project enforces the following discipline:

* **Version Control:** Single monorepo on GitHub (`edgepulse-data-pipeline`) with the following directory layout:
  ```text
  edgepulse-data-pipeline/
  ├── edge/          # Producer scripts for Termux (Python) and NodeMCU (C++/MicroPython)
  ├── infra/         # Docker Compose files and configs for Raspberry Pi & Laptop
  ├── spark_jobs/    # PySpark transformation scripts (Bronze -> Silver -> Gold)
  ├── airflow_dags/  # Airflow DAG definitions for pipeline orchestration
  └── docs/          # Architecture notes, schemas, and runbooks
  ```
* **Branching Strategy:** Never commit directly to `main`. Create feature branches (e.g., `feat/pi-minio-setup`) and merge via Pull Request once verified.
* **Infrastructure as Code (IaC):** Use `docker-compose.yml` for services on both the Pi and the Laptop so everything is reproducible. Keep secrets and local IP addresses in untracked `.env` files.
* **Definition of Done (DoD):** A ticket is only **Done** when:
  1. The code runs without manual hacks.
  2. Basic error handling is implemented.
  3. Changes are committed and merged to Git.
  4. A brief `README` note is added explaining how to start/stop the component.

---

## 3. Getting Started

*(This section will be expanded as Sprint 1–4 components are deployed.)*

1. Clone the repository onto your development machine (Laptop) and deployment targets (Raspberry Pi, Termux):
   ```bash
   git clone <your-repo-url>
   cd edgepulse-data-pipeline
   ```
2. Create a local `.env` file for device-specific configurations and credentials.
3. Launch services via Docker Compose from the `/infra` directory.