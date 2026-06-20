# Quick Command Reference

## 🚀 Quick Start

```bash
# One-command setup
make init

# Or manually:
docker-compose build
docker-compose up -d
make db-init
```

## 📊 Monitor Pipeline

```bash
# View Airflow web UI
# Open http://localhost:8080

# Watch logs in real-time
make logs

# Check service health
docker-compose ps
```

## 🔄 Run Pipeline

**Option 1: Via Airflow UI (Recommended)**
1. Go to http://localhost:8080
2. Click on `healthcare_data_pipeline` DAG
3. Press the play button (▶️)
4. Click on tasks to see logs

**Option 2: Via CLI**
```bash
# Trigger DAG
docker-compose exec airflow-webserver airflow dags trigger healthcare_data_pipeline

# Wait for completion
docker-compose exec airflow-webserver airflow dags list-runs --dag-id healthcare_data_pipeline
```

**Option 3: Manual Script Execution**
```bash
docker-compose exec spark-pipeline python src/scripts/bronze_to_silver.py
docker-compose exec spark-pipeline python src/scripts/silver_to_gold.py
```

## 🧪 Testing

```bash
# Verify Spark is working
make test-spark

# Run full pipeline
make test-pipeline

# Check output data
docker-compose exec spark-pipeline ls -lh data/gold/
```

## 🗂️ File Management

```bash
# View data files
docker-compose exec spark-pipeline ls -la data/bronze/landing/
docker-compose exec spark-pipeline ls -la data/silver/
docker-compose exec spark-pipeline ls -la data/gold/

# Check file sizes
docker-compose exec spark-pipeline du -sh data/*/
```

## 📝 Logs

```bash
# All services
make logs

# Specific service
docker-compose logs airflow-scheduler -f
docker-compose logs airflow-webserver -f
docker-compose logs postgres -f

# Search logs
docker-compose logs | grep "ERROR"
docker-compose logs | grep "bronze_to_silver"

# Last N lines
docker-compose logs --tail 100
```

## 🛠️ Troubleshooting

```bash
# View current running tasks
docker-compose exec airflow-webserver airflow tasks list healthcare_data_pipeline

# Check DAG syntax
docker-compose exec airflow-webserver airflow dags test healthcare_data_pipeline

# Restart a specific container
docker-compose restart airflow-scheduler

# Clear Airflow task history
docker-compose exec airflow-webserver airflow dags delete healthcare_data_pipeline --yes

# Full database reset
make db-reset
```

## 💾 Database

```bash
# Connect to PostgreSQL
docker-compose exec postgres psql -U airflow -d airflow

# Backup database
docker-compose exec postgres pg_dump -U airflow airflow > backup.sql

# Restore database
docker-compose exec -T postgres psql -U airflow airflow < backup.sql
```

## 🧹 Cleanup

```bash
# Stop services (keep volumes)
docker-compose down

# Remove everything
docker-compose down -v

# Clean Docker system
docker system prune -a
```

## 🔐 Airflow Administration

```bash
# Change admin password
docker-compose exec airflow-webserver airflow users modify admin --password newpassword

# Create new user
docker-compose exec airflow-webserver airflow users create \
  --username john --password secret123 --firstname John --lastname Doe \
  --role Viewer --email john@example.com

# List users
docker-compose exec airflow-webserver airflow users list

# Reset admin password
docker-compose exec airflow-webserver airflow users delete admin --yes
docker-compose exec airflow-webserver airflow users create \
  --username admin --password admin --firstname Admin --lastname User \
  --role Admin --email admin@example.com
```

## 📈 Performance

```bash
# View resource usage
docker stats

# Adjust concurrency (edit docker-compose.prod.yml)
# AIRFLOW__CORE__PARALLELISM=8
# AIRFLOW__CORE__DAG_CONCURRENCY=4

# Monitor Airflow metrics
# http://localhost:8080/admin/stats/
```

## 📚 Useful Files

- **DAG Definition**: `src/airflow/dags/healthcare_pipeline_dag.py`
- **Pipeline Scripts**: `src/scripts/bronze_to_silver.py`, `silver_to_gold.py`
- **Config**: `.env.airflow`
- **Docker Setup**: `docker-compose.yml`, `Dockerfile`
- **Documentation**: `DOCKER_AIRFLOW_SETUP.md`

## 🔗 Quick Links

- Airflow Web UI: http://localhost:8080
- Airflow REST API: http://localhost:8080/api/v1
- PostgreSQL: localhost:5432
- Admin User: admin / admin

## 💡 Tips

1. **Always check logs first**: 90% of issues are visible in logs
2. **Use `make` commands**: More convenient than full docker-compose commands
3. **Monitor resource usage**: Watch memory/CPU if pipeline is slow
4. **Backup before major changes**: Always backup database before upgrades
5. **Test in dev first**: Use `make dev` before deploying to production
