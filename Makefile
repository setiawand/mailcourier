.PHONY: help build up down logs clean dev prod test

# Default target
help:
	@echo "MailCourier Docker Management"
	@echo "============================="
	@echo "Available commands:"
	@echo "  make build     - Build all Docker images"
	@echo "  make up        - Start all services (production)"
	@echo "  make down      - Stop all services"
	@echo "  make logs      - Show logs from all services"
	@echo "  make clean     - Remove all containers, images, and volumes"
	@echo "  make dev       - Start development environment"
	@echo "  make dev-down  - Stop development environment"
	@echo "  make prod      - Start production environment with nginx"
	@echo "  make test      - Run tests"
	@echo "  make migrate   - Run database migrations"
	@echo "  make seed      - Seed database with sample data"
	@echo "  make backup    - Backup database"
	@echo "  make restore   - Restore database from backup"

# Build all images
build:
	@echo "Building Docker images..."
	docker-compose build

# Start production environment
up:
	@echo "Starting MailCourier (Production)..."
	docker-compose up -d
	@echo "Services started. Frontend: http://localhost:3000, Backend: http://localhost:8000"

# Stop all services
down:
	@echo "Stopping all services..."
	docker-compose down
	docker-compose -f docker-compose.dev.yml down

# Show logs
logs:
	@echo "Showing logs..."
	docker-compose logs -f

# Clean up everything
clean:
	@echo "Cleaning up Docker resources..."
	docker-compose down -v --remove-orphans
	docker-compose -f docker-compose.dev.yml down -v --remove-orphans
	docker system prune -af
	docker volume prune -f

# Development environment
dev:
	@echo "Starting MailCourier (Development)..."
	docker-compose -f docker-compose.dev.yml up -d
	@echo "Development environment started. Frontend: http://localhost:3000, Backend: http://localhost:8000"

# Stop development environment
dev-down:
	@echo "Stopping development environment..."
	docker-compose -f docker-compose.dev.yml down

# Production with nginx
prod:
	@echo "Starting MailCourier (Production with Nginx)..."
	docker-compose --profile production up -d
	@echo "Production environment started. Access via: http://localhost"

# Run tests
test:
	@echo "Running tests..."
	docker-compose exec backend python -m pytest
	docker-compose exec frontend npm test

# Database migrations
migrate:
	@echo "Running database migrations..."
	docker-compose exec backend alembic upgrade head

# Seed database
seed:
	@echo "Seeding database with sample data..."
	docker-compose exec backend python -c "from app.core.seed import seed_database; seed_database()"

# Backup database
backup:
	@echo "Creating database backup..."
	mkdir -p backups
	docker-compose exec postgres pg_dump -U mailcourier mailcourier > backups/backup_$(shell date +%Y%m%d_%H%M%S).sql
	@echo "Backup created in backups/ directory"

# Restore database
restore:
	@echo "Restoring database from backup..."
	@echo "Usage: make restore BACKUP_FILE=backups/backup_YYYYMMDD_HHMMSS.sql"
	@if [ -z "$(BACKUP_FILE)" ]; then echo "Please specify BACKUP_FILE"; exit 1; fi
	docker-compose exec -T postgres psql -U mailcourier -d mailcourier < $(BACKUP_FILE)

# Show service status
status:
	@echo "Service Status:"
	docker-compose ps

# Show resource usage
stats:
	@echo "Resource Usage:"
	docker stats --no-stream

# Enter backend container
backend-shell:
	@echo "Entering backend container..."
	docker-compose exec backend /bin/bash

# Enter frontend container
frontend-shell:
	@echo "Entering frontend container..."
	docker-compose exec frontend /bin/sh

# Enter database container
db-shell:
	@echo "Entering database container..."
	docker-compose exec postgres psql -U mailcourier -d mailcourier

# View backend logs
backend-logs:
	@echo "Backend logs:"
	docker-compose logs -f backend

# View frontend logs
frontend-logs:
	@echo "Frontend logs:"
	docker-compose logs -f frontend

# View database logs
db-logs:
	@echo "Database logs:"
	docker-compose logs -f postgres