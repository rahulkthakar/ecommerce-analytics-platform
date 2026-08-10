# ecommerce-analytics-platform

An end-to-end data engineering project that unifies e-commerce data from multiple
sources, lands raw files in an **AWS S3** data-lake zone, loads them into a
**Snowflake** warehouse, transforms them with **dbt**, orchestrates with
**Airflow**, and serves business metrics through a **Metabase** dashboard. Built
rootless with Podman and version-controlled in Git.

## What this platform answers

It unifies **orders, payments, and ad spend** to produce business metrics such as
**blended ROAS**, **profit-per-order**, and **customer LTV** — turning scattered
source data into one trusted view of the business.

## Data flow diagram

```
SOURCES  →  INGESTION  →  RAW LANDING  →  RAW STORAGE  →  TRANSFORMATION  →  SERVING
(Shopify,    (Python)      (AWS S3          (Snowflake      (dbt: clean,       (Metabase
 Stripe,                    data lake)       bronze          model, test →      dashboards)
 ads)                                        tables)         silver + gold)

 Load path : S3 files → Snowflake external stage → COPY INTO → bronze tables

 Orchestration + Monitoring : Apache Airflow
 Containerization           : Podman (rootless)
 Languages                  : Python, SQL
 Version control + CI       : Git (dbt tests run on commit)
```

## Stages

### Stage 1: Sources
- External APIs (Shopify orders, Stripe payments, ad-platform spend).
- For this project, sources are simulated as CSV/JSON so the data is controlled
  and reproducible.

### Stage 2: Ingestion
- Python code (run in a Podman container) calls the sources, extracts raw data,
  and writes it **untouched** as files (CSV/JSON) into an **AWS S3** bucket.
- Pattern is **ELT**: land raw first, transform later inside the warehouse.

### Stage 3: Raw landing + raw storage (Bronze)
- **Raw landing zone — AWS S3:** extracted files land as-is in an S3 bucket. S3 is
  cheap object storage that acts as the data-lake landing zone, preserving every
  raw file for replay and audit.
- **Load into Snowflake:** a Snowflake **external stage** points at the S3 bucket,
  and a **`COPY INTO`** command loads the files into the **bronze schema** (raw
  tables) in Snowflake.
- **Load path:** `S3 files → Snowflake external stage → COPY INTO → bronze tables`.
- This mirrors real-world Snowflake-on-AWS architecture: S3 is the landing zone,
  the external stage is the bridge, and `COPY INTO` performs the load.
- *Setup note:* requires an AWS S3 bucket plus a Snowflake **storage integration**
  (IAM permissions letting Snowflake read the bucket).

### Stage 4: Transformation (Silver + Gold)
- **dbt** (run in a Podman container) cleans, models, and tests the bronze data.
- Produces two layers:
  - **Silver** — cleaned, deduplicated, typed, standardized tables.
  - **Gold** — aggregated, business-ready metrics (revenue, blended ROAS, LTV,
    profit-per-order).
- **Data quality** is enforced with dbt tests (uniqueness, not-null, referential
  integrity) at the Silver layer before data is promoted to Gold.

### Stage 5: Serving
- **Metabase** (self-hosted in a Podman container) connects to the Snowflake
  **Gold** tables and presents business dashboards.
- Serving is the final, human-facing stage: everything before it is plumbing;
  Metabase is where the metrics become visible charts (revenue trend, blended
  ROAS by channel, customer LTV).
- This dashboard is the visible payoff of the entire pipeline.

### Orchestration + Monitoring
- **Apache Airflow** (running locally in Podman) schedules and runs the full
  pipeline as a DAG: ingest → load bronze → dbt transform (silver + gold), and
  alerts on failure.

## ETL vs ELT

- **ETL** — Extract, Transform, Load (transform *before* loading).
- **ELT** — Extract, Load, Transform (load raw first, transform in the warehouse).
- This project uses **ELT**: storage is cheap, so we save the raw data to storage
  first. This enables **replay** later and supports **auditing**.
- We would still use **ETL** in cases such as: loading sensitive data (e.g. **PII**)
  that must be stripped or masked *before* it lands, or when the source is very
  large and we only need a small slice of it.

## Why Snowflake

- Snowflake **separates storage and compute**, so we pay for each **separately**,
  which reduces overall cost.
- Compute warehouses **auto-suspend** when idle, so we only pay for what we use.
- Snowflake also appears frequently in job postings, making it a practical choice.

## Medallion architecture (Bronze → Silver → Gold)

- **Bronze** — raw data, as it arrived from the sources (untouched, auditable).
- **Silver** — cleaned, deduplicated, typed, and standardized data.
- **Gold** — aggregated data, ready to be used by the business.
- The layers are kept separate so raw data is always preserved (replay/audit),
  transformations are traceable, and each stage has a single clear responsibility.

## Tech stack

| Layer | Tool |
|---|---|
| Infrastructure | Terraform (AWS provisioning) |
| Ingestion | Python |
| Raw landing zone | AWS S3 |
| Raw storage | Snowflake (bronze, via external stage + COPY INTO) |
| Transformation | dbt (silver + gold) |
| Data quality | dbt tests |
| Orchestration | Apache Airflow |
| Serving | Metabase |
| Containerization | Podman (rootless) |
| Version control / CI | Git |

## Status

Built as a 30-day end-to-end data engineering project. See `docs/` for the
architecture diagram and build notes.
