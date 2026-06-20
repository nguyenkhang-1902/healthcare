# Healthcare Data Pipeline with Docker & Airflow

## Project Structure

```
├── src/
│   ├── scripts/              # Data processing scripts
│   │   ├── test_spark.py
│   │   ├── bronze_to_silver.py
│   │   └── silver_to_gold.py
│   └── airflow/
│       ├── dags/            # Airflow DAGs
│       ├── plugins/         # Custom Airflow plugins
│       └── logs/            # Airflow logs
├── data/
│   ├── bronze/              # Raw data
│   ├── silver/              # Cleaned data
│   └── gold/                # ML-ready data
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── .env.airflow
```

## Quick Start

### Prerequisites
- Docker
- Docker Compose
- At least 4GB RAM available

### 1. Build and Start Services

```bash
# Build images and start all services
docker-compose up -d

# Wait for services to be healthy (30-60 seconds)
docker-compose ps
```

### 2. Access Airflow Web UI

- **URL**: http://localhost:8080
- **Default Credentials**:
  - Username: `admin`
  - Password: `admin`

### 3. Trigger the Pipeline

Once Airflow UI is accessible:

1. Go to DAGs list
2. Find `healthcare_data_pipeline`
3. Click the play button (▶️) to trigger the DAG
4. Monitor task execution in real-time

## Services Running

| Service | Port | Purpose |
|---------|------|---------|
| Airflow Webserver | 8080 | UI & REST API |
| PostgreSQL | 5432 | Airflow metadata database |
| Spark Container | - | Data processing |

## Data Pipeline Stages

### 1. Bronze → Silver (Data Cleaning)
- **Tasks**: `bronze_to_silver_transformation`
- **Input**: `data/bronze/landing/` (patients.csv, encounters.csv)
- **Output**: `data/silver/` (parquet files)
- **Processing**:
  - HIPAA compliance: Hash sensitive PII (SSN, name, documents)
  - Deduplication
  - Date format standardization

### 2. Silver → Gold (Feature Engineering)
- **Task**: `silver_to_gold_transformation`
- **Input**: `data/silver/` (cleaned data)
- **Output**: `data/gold/feature_store` (ML-ready data)
- **Processing**:
  - Join patient & encounter data
  - Calculate visit statistics
  - Engineer ML features (age, readmission target)

### 3. Validation
- **Task**: `validate_output`
- **Checks**: Output directory size and completeness

## Viewing Logs

### From Web UI
- Airflow → Task Logs (click task → Log tab)

### From Command Line

```bash
# Scheduler logs
docker-compose logs airflow-scheduler

# Webserver logs
docker-compose logs airflow-webserver

# All services
docker-compose logs -f
```

## Run Manual Tests

```bash
# Test Spark installation
docker-compose exec spark-pipeline python src/scripts/test_spark.py

# Run pipeline manually
docker-compose exec spark-pipeline python src/scripts/bronze_to_silver.py
docker-compose exec spark-pipeline python src/scripts/silver_to_gold.py
```

## Stop Services

```bash
# Stop without removing volumes
docker-compose stop

# Remove everything (except data volumes)
docker-compose down

# Remove everything including data
docker-compose down -v
```

## Troubleshooting

### Airflow won't start
```bash
# Check logs
docker-compose logs airflow-webserver

# Rebuild without cache
docker-compose down -v
docker-compose build --no-cache
docker-compose up -d
```

### Pipeline fails
1. Check Airflow UI → Failed DAG → Task Logs
2. Verify data files exist: `docker-compose exec spark-pipeline ls -la data/bronze/`
3. Check permissions: `docker-compose exec spark-pipeline ls -la data/`

### Database issues
```bash
# Reset database
docker-compose down -v
docker-compose up postgres -d
docker-compose run airflow-webserver airflow db init
```

## Monitoring & Maintenance

### Check Resource Usage
```bash
docker stats
```

### Backup Data
```bash
# Backup database
docker-compose exec postgres pg_dump -U airflow airflow > airflow_backup.sql

# Backup data volumes
docker run --rm -v healthcare_postgres_data:/data -v $(pwd):/backup \
  alpine tar czf /backup/postgres_backup.tar.gz -C /data .
```

## Environment Variables

Edit `.env.airflow` to customize:
- Database credentials
- Airflow settings
- Logging configuration

## Next Steps

1. **Schedule DAG**: Edit `schedule_interval` in `healthcare_pipeline_dag.py`
2. **Add Alerts**: Configure email notifications in Airflow
3. **Scale**: Replace LocalExecutor with CeleryExecutor for distributed processing
4. **Monitor**: Set up Prometheus & Grafana for metrics
