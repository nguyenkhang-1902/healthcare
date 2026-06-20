#!/bin/bash

# Healthcare Data Pipeline - Docker & Airflow Deployment Script

set -e

echo "🏥 Healthcare Data Pipeline Setup"
echo "=================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check prerequisites
echo "📋 Checking prerequisites..."

if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker is not installed${NC}"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}❌ Docker Compose is not installed${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Docker and Docker Compose found${NC}"

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p src/airflow/{dags,plugins,logs}
mkdir -p data/{bronze/landing,silver,gold}
echo -e "${GREEN}✓ Directories created${NC}"

# Build images
echo "🔨 Building Docker images..."
docker-compose build --no-cache

echo -e "${GREEN}✓ Images built successfully${NC}"

# Start services
echo "🚀 Starting services..."
docker-compose up -d

# Wait for database to be ready
echo "⏳ Waiting for PostgreSQL to be ready..."
sleep 10

# Initialize Airflow database
echo "🗄️  Initializing Airflow database..."
docker-compose exec -T airflow-webserver airflow db init

# Create admin user
echo "👤 Creating admin user..."
docker-compose exec -T airflow-webserver airflow users create \
    --username admin \
    --password admin \
    --firstname Admin \
    --lastname User \
    --role Admin \
    --email admin@example.com || echo "Admin user may already exist"

# Check if services are healthy
echo "🏥 Waiting for services to be healthy..."
sleep 15

# Verify services
echo "✅ Service Status:"
docker-compose ps

echo ""
echo -e "${GREEN}=================================="
echo "🎉 Setup Complete!"
echo "==================================${NC}"
echo ""
echo "📊 Airflow Web UI: http://localhost:8080"
echo "👤 Username: admin"
echo "🔐 Password: admin"
echo ""
echo "📝 Next steps:"
echo "1. Open http://localhost:8080 in your browser"
echo "2. Navigate to DAGs"
echo "3. Find 'healthcare_data_pipeline' and trigger it"
echo "4. Monitor task execution in real-time"
echo ""
echo "📚 Documentation: See DOCKER_AIRFLOW_SETUP.md"
echo ""
