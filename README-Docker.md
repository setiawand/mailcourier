# MailCourier Docker Setup

This guide explains how to run MailCourier using Docker and Docker Compose.

## Prerequisites

- Docker (version 20.10 or higher)
- Docker Compose (version 2.0 or higher)
- Git

## Quick Start

### 1. Clone the Repository

```bash
git clone git@github.com:setiawand/mailcourier.git
cd mailcourier
```

### 2. Environment Setup

```bash
# Copy environment template
cp .env.example .env

# Edit environment variables
nano .env
```

### 3. Start the Application

#### Development Mode

```bash
# Start development environment with hot reload
make dev

# Or using docker-compose directly
docker-compose -f docker-compose.dev.yml up -d
```

#### Production Mode

```bash
# Start production environment
make up

# Or with nginx reverse proxy
make prod
```

## Available Services

| Service | Port | Description |
|---------|------|-------------|
| Frontend | 3000 | Next.js application |
| Backend | 8000 | FastAPI application |
| PostgreSQL | 5432 | Database |
| Redis | 6379 | Cache and sessions |
| Nginx | 80/443 | Reverse proxy (production) |

## Docker Commands

### Using Makefile (Recommended)

```bash
# Show all available commands
make help

# Build all images
make build

# Start development environment
make dev

# Start production environment
make up

# Stop all services
make down

# View logs
make logs

# Clean up everything
make clean

# Run tests
make test

# Database operations
make migrate
make seed
make backup
make restore BACKUP_FILE=backups/backup_20240101_120000.sql
```

### Using Docker Compose Directly

```bash
# Development
docker-compose -f docker-compose.dev.yml up -d
docker-compose -f docker-compose.dev.yml down

# Production
docker-compose up -d
docker-compose down

# Production with nginx
docker-compose --profile production up -d

# View logs
docker-compose logs -f
docker-compose logs -f backend
docker-compose logs -f frontend

# Execute commands in containers
docker-compose exec backend bash
docker-compose exec frontend sh
docker-compose exec postgres psql -U mailcourier -d mailcourier
```

## Environment Variables

### Required Variables

```env
# Database
POSTGRES_DB=mailcourier
POSTGRES_USER=mailcourier
POSTGRES_PASSWORD=your-secure-password

# Security
SECRET_KEY=your-secret-key-change-in-production
JWT_SECRET_KEY=your-jwt-secret-key

# SMTP (for sending emails)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

### Optional Variables

```env
# Redis
REDIS_URL=redis://redis:6379

# Frontend
FRONTEND_URL=http://localhost:3000
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1

# Application
APP_NAME=MailCourier
DEBUG=false
LOG_LEVEL=INFO
```

## Development Workflow

### 1. Start Development Environment

```bash
make dev
```

This starts:
- PostgreSQL database
- Redis cache
- Backend with hot reload
- Frontend with hot reload

### 2. Make Changes

- Backend changes: Edit files in `./backend/` - changes are automatically reloaded
- Frontend changes: Edit files in `./frontend/src/` - changes are automatically reloaded

### 3. Run Tests

```bash
# Run all tests
make test

# Run backend tests only
docker-compose exec backend python -m pytest

# Run frontend tests only
docker-compose exec frontend npm test
```

### 4. Database Operations

```bash
# Run migrations
make migrate

# Seed with sample data
make seed

# Access database shell
make db-shell

# Backup database
make backup
```

## Production Deployment

### 1. Environment Setup

```bash
# Create production environment file
cp .env.example .env.production

# Edit production variables
nano .env.production
```

### 2. SSL Configuration (Optional)

```bash
# Create SSL directory
mkdir -p nginx/ssl

# Add your SSL certificates
cp your-cert.pem nginx/ssl/cert.pem
cp your-key.pem nginx/ssl/key.pem

# Update nginx configuration
nano nginx/nginx.conf
```

### 3. Deploy

```bash
# Build and start production environment
make build
make prod

# Or without nginx
make up
```

## Troubleshooting

### Common Issues

1. **Port conflicts**
   ```bash
   # Check what's using the ports
   lsof -i :3000
   lsof -i :8000
   lsof -i :5432
   ```

2. **Permission issues**
   ```bash
   # Fix file permissions
   sudo chown -R $USER:$USER .
   ```

3. **Database connection issues**
   ```bash
   # Check database logs
   make db-logs
   
   # Restart database
   docker-compose restart postgres
   ```

4. **Build issues**
   ```bash
   # Clean and rebuild
   make clean
   make build
   ```

### Logs and Debugging

```bash
# View all logs
make logs

# View specific service logs
make backend-logs
make frontend-logs
make db-logs

# Enter container for debugging
make backend-shell
make frontend-shell

# Check service status
make status

# Check resource usage
make stats
```

### Health Checks

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000/docs
- Backend Health: http://localhost:8000/health

## File Structure

```
.
├── docker-compose.yml          # Production configuration
├── docker-compose.dev.yml      # Development configuration
├── .env.example                 # Environment template
├── Makefile                     # Docker management commands
├── nginx/
│   └── nginx.conf              # Nginx configuration
├── backend/
│   ├── Dockerfile              # Production backend image
│   ├── Dockerfile.dev          # Development backend image
│   └── requirements.txt        # Python dependencies
└── frontend/
    ├── Dockerfile              # Production frontend image
    ├── Dockerfile.dev          # Development frontend image
    └── package.json            # Node.js dependencies
```

## Security Considerations

1. **Change default passwords** in production
2. **Use strong secret keys** for JWT and application security
3. **Enable SSL/TLS** for production deployments
4. **Configure firewall** to restrict access to necessary ports only
5. **Regular updates** of base images and dependencies
6. **Monitor logs** for suspicious activities

## Performance Optimization

1. **Resource limits**: Configure memory and CPU limits in docker-compose files
2. **Database tuning**: Optimize PostgreSQL configuration for your workload
3. **Caching**: Utilize Redis for session storage and API caching
4. **Load balancing**: Use multiple backend instances behind nginx
5. **Monitoring**: Implement health checks and monitoring solutions

## Backup and Recovery

```bash
# Create backup
make backup

# List backups
ls -la backups/

# Restore from backup
make restore BACKUP_FILE=backups/backup_20240101_120000.sql
```

## Support

For issues and questions:
1. Check the logs using `make logs`
2. Review this documentation
3. Check the main README.md for application-specific information
4. Create an issue on GitHub