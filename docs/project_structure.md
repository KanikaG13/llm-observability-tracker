# Project Structure

llm-observability-tracker
│
├── airflow
│   └── dags
│
├── dashboard
│   └── alerts.csv
│
├── data
│   ├── bronze
│   ├── silver
│   ├── gold
│   └── alerts
│
├── docs
│   ├── bigquery_design.md
│   ├── project_architecture.md
│   └── project_structure.md
│
├── scripts
│   ├── generate_logs.py
│   ├── bronze_to_silver.py
│   ├── silver_to_gold.py
│   ├── build_dimensions.py
│   ├── build_fact_table.py
│   ├── generate_alerts.py
│   ├── export_alerts.py
│   └── export_for_dashboard.py
│
├── sql
│   ├── analytics_queries.sql
│   └── bigquery
│       └── analytics_queries.sql
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
