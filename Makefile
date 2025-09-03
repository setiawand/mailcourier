.PHONY: help build up down logs clean dev-up dev-down test migrate seed

# Default target
help:
	@echo "MailCourier Docker Commands"
	@echo "==========================="
	@echo "Production:"
	@echo "  build     - Build all Docker images"
	@echo "  up        - Start all services in production mode"
	@echo "  down      - Stop all services"
	@echo "  logs      - View logs from all services"
	@echo "  clean     - Remove all containers, volumes, and images"
	@echo ""
	@echo "Development:"
	@echo "  dev-up    - Start all services in development mode"
	@echo "  dev-down  - Stop development services"
	@echo "  dev-logs  - View development logs"
	@echo ""
	@echo "Database:"
	@echo "  migrate   - Run database migrations"
	@echo "  seed      - Seed database with sample data"
	@echo ""
	@echo "Testing:"
	@echo "  test      - Run backend tests"
	@echo "  test-fe   - Run frontend tests"

# Production commands
build:
	@echo "Building Docker images..."
	docker-compose build

up:
	@echo "Starting production services..."
	docker-compose up -d
	@echo "Services started. Access:"
	@echo "  Frontend: http://localhost:3000"
	@echo "  Backend API: http://localhost:8000"
	@echo "  API Docs: http://localhost:8000/docs"

down:
	@echo "Stopping all services..."
	docker-compose down

logs:
	@echo "Viewing logs (Ctrl+C to exit)..."
	docker-compose logs -f

clean:
	@echo "Cleaning up Docker resources..."
	docker-compose down -v --rmi all --remove-orphans
	docker system prune -f

# Development commands
dev-up:
	@echo "Starting development services..."
	docker-compose -f docker-compose.dev.yml up -d
	@echo "Development services started. Access:"
	@echo "  Frontend: http://localhost:3000"
	@echo "  Backend API: http://localhost:8000"
	@echo "  API Docs: http://localhost:8000/docs"

dev-down:
	@echo "Stopping development services..."
	docker-compose -f docker-compose.dev.yml down

dev-logs:
	@echo "Viewing development logs (Ctrl+C to exit)..."
	docker-compose -f docker-compose.dev.yml logs -f

# Database commands
migrate:
	@echo "Running database migrations..."
	docker-compose exec backend alembic upgrade head

seed:
	@echo "Seeding database with sample data..."
	docker-compose exec backend python -c "from app.db.init_db import init_db; init_db()"

# Testing commands
test:
	@echo "Running backend tests..."
	docker-compose exec backend pytest tests/ -v

test-fe:
	@echo "Running frontend tests..."
	docker-compose exec frontend npm test

# Health check
health:
	@echo "Checking service health..."
	@echo "Backend health:"
	@curl -f http://localhost:8000/health || echo "Backend not responding"
	@echo "\nFrontend health:"
	@curl -f http://localhost:3000 || echo "Frontend not responding"

# Database backup
backup:
	@echo "Creating database backup..."
	@mkdir -p backups
	docker-compose exec postgres pg_dump -U postgres mailcourier > backups/backup_$(shell date +%Y%m%d_%H%M%S).sql
	@echo "Backup created in backups/ directory"

# Database restore
restore:
	@echo "Restoring database from backup..."
	@read -p "Enter backup file path: " backup_file; \
	docker-compose exec -T postgres psql -U postgres -d mailcourier < $$backup_file

# View service status
status:
	@echo "Service Status:"
	docker-compose ps