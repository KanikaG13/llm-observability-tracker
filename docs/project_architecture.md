# LLM Observability Tracker Architecture

## Project Overview

The project simulates observability monitoring for Large Language Model (LLM) applications using a Medallion Data Architecture.

---

## End-to-End Flow

Data Generator
↓
Bronze Layer
↓
Silver Layer
↓
Gold Layer
↓
Warehouse
↓
Analytics
↓
Alert Engine
↓
Dashboard
↓
Airflow
↓
Docker
↓
BigQuery (Future)

---

## Components

### Data Generator

Generates synthetic LLM usage logs.

---

### Bronze Layer

Stores raw JSON logs.

---

### Silver Layer

Applies cleansing and validation.

---

### Gold Layer

Creates business-ready datasets.

---

### Warehouse Layer

Builds:

* Fact Table
* Dimension Tables

Star Schema:

dim_users
|
|
dim_models --- fact_llm_calls --- dim_features

---

### Analytics Layer

SQL queries used for KPI generation.

---

### Alert Engine

Detects:

* High Cost
* High Latency
* Token Spikes

---

### Dashboard Layer

Power BI dashboards:

* Executive Summary
* Cost Analysis
* User Analytics
* Performance
* Alert Monitoring

---

### Orchestration

Apache Airflow DAG:

generate_logs
↓
bronze_to_silver
↓
silver_to_gold
↓
build_dimensions
↓
build_fact_table
↓
generate_alerts

---

### Containerization

Docker image and Docker Compose deployment.

---

### Future Cloud Architecture

Spark
↓
GCS
↓
BigQuery
↓
Looker Studio

---

## Technologies Used

* Python
* PySpark
* Apache Airflow
* Power BI
* Docker
* SQL
* BigQuery (Design)
