# BigQuery Migration Design

## Objective

Migrate the local LLM Observability Warehouse to Google BigQuery for scalable cloud analytics.

---

## BigQuery Dataset

Dataset Name:

llm_observability

---

## Tables

### Fact Table

fact_llm_calls

Contains:

* user_id
* model_id
* feature_id
* event_date
* cost_usd
* latency
* tokens_in
* tokens_out

---

### Dimension Tables

dim_users

* user_id
* user_name
* tenant
* country

dim_models

* model_id
* model_name

dim_features

* feature_id
* feature_name

---

### Alert Table

alerts

Contains generated monitoring alerts:

* alert_type
* event_date
* value
* message

---

## Cloud Architecture

Local Spark
↓
Parquet Files
↓
Google Cloud Storage
↓
BigQuery Dataset
↓
Looker Studio / Power BI

---

## Future Enhancements

* Incremental Loads
* Partitioned Tables
* Clustered Tables
* Scheduled Queries
* BigQuery Data Transfer Service
* Cloud Composer (Managed Airflow)

---

## Benefits

* Serverless Analytics
* Petabyte Scale
* SQL Optimization
* Integration with Looker Studio
* Production Monitoring
