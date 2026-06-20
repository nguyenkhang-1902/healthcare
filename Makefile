.PHONY: help build up down logs test clean restart init dev prod

help:
	@echo "🏥 Healthcare Data Pipeline - Make Commands"
	@echo "==========================================="
	@echo ""
	@echo "Setup & Deployment:"
	@echo "  make init          - Initialize and start all services (first run)"
	@echo "  make build         - Build Docker images"
	@echo "  make up            - Start all services"
	@echo "  make down          - Stop all services"
	@echo "  make restart       - Restart all services"
	@echo ""
	@echo "Development:"
	@echo "  make dev           - Start with development overrides"
	@echo "  make prod          - Start with production overrides"
	@echo ""
	@echo "Monitoring & Logs:"
	@echo "  make logs          - View logs from all services"
	@echo "  make logs-web      - View Airflow webserver logs"
	@echo "  make logs-scheduler- View Airflow scheduler logs"
	@echo "  make status        - Check service status"
	@echo ""
	@echo "Testing & Validation:"
	@echo "  make test-spark    - Test Spark installation"
	@echo "  make test-pipeline - Run pipeline manually"
	@echo ""
	@echo "Database:"
	@echo "  make db-init       - Initialize Airflow database"
	@echo "  make db-reset      - Reset database (⚠️  WARNING: Destructive)"
	@echo ""
	@echo "Cleanup:"
	@echo "  make clean         - Remove containers and volumes"
	@echo "  make clean-full    - Remove everything including data"
	@echo ""
	@echo "URLs:"
	@echo "  Airflow UI:  http://localhost:8080"
	@echo "  PostgreSQL:  localhost:5432"
	@echo ""

init: build up db-init
	@echo "✅ Setup complete! Airflow available at http://localhost:8080"

build:
	docker-compose build --no-cache

up:
	docker-compose up -d
	@echo "⏳ Waiting for services to be healthy..."
	@sleep 15
	@echo "✅ Services started"

down:
	docker-compose down

restart: down up

dev: build
	docker-compose -f docker-compose.yml -f docker-compose.dev.yml up -d
	@echo "✅ Development environment started (debug logging enabled)"

prod: build
	docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
	@echo "✅ Production environment started (resource limits applied)"

logs:
	docker-compose logs -f

logs-web:
	docker-compose logs -f airflow-webserver

logs-scheduler:
	docker-compose logs -f airflow-scheduler

status:
	docker-compose ps

test-spark:
	docker-compose exec spark-pipeline python src/scripts/test_spark.py

test-pipeline:
	docker-compose exec spark-pipeline python src/scripts/bronze_to_silver.py
	docker-compose exec spark-pipeline python src/scripts/silver_to_gold.py

db-init:
	docker-compose exec -T airflow-webserver airflow db init
	docker-compose exec -T airflow-webserver airflow users create \
		--username admin --password admin --firstname Admin --lastname User \
		--role Admin --email admin@example.com 2>/dev/null || true
	@echo "✅ Database initialized"

db-reset:
	@echo "⚠️  WARNING: This will delete all Airflow metadata and DAG history"
	@read -p "Are you sure? (type 'yes' to confirm): " confirm && \
	if [ "$$confirm" = "yes" ]; then \
		docker-compose down -v && \
		docker-compose up -d && \
		sleep 15 && \
		make db-init && \
		echo "✅ Database reset complete"; \
	else \
		echo "Cancelled"; \
	fi

clean:
	docker-compose down

clean-full:
	docker-compose down -v
	@echo "✅ All containers and volumes removed"

ps: status

shell-web:
	docker-compose exec airflow-webserver bash

shell-spark:
	docker-compose exec spark-pipeline bash

shell-db:
	docker-compose exec postgres psql -U airflow -d airflow
