# MailCourier

A modern email marketing platform built with FastAPI and Next.js, inspired by Listmonk.

## Features

- 📧 **Email Campaign Management** - Create, schedule, and send email campaigns
- 👥 **Subscriber Management** - Import, manage, and segment subscribers
- 📝 **Template System** - Rich email templates with Jinja2 templating
- 📊 **Analytics & Tracking** - Campaign performance and subscriber engagement
- 🔐 **Authentication** - JWT-based secure authentication
- 🚀 **Background Processing** - Celery-powered email queue processing
- 🐳 **Docker Ready** - Complete containerization setup

## Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **SQLAlchemy** - Database ORM
- **PostgreSQL** - Primary database
- **Redis** - Caching and message broker
- **Celery** - Background task processing
- **Jinja2** - Email template engine

### Frontend
- **Next.js 14** - React framework with App Router
- **TypeScript** - Type-safe JavaScript
- **Tailwind CSS** - Utility-first CSS framework
- **Shadcn/ui** - Modern UI components

## Quick Start with Docker

### Prerequisites
- Docker and Docker Compose installed
- Git

### 1. Clone the Repository
```bash
git clone <repository-url>
cd mailcourier
```

### 2. Environment Configuration
Copy the production environment template:
```bash
cp .env.production .env
```

Edit `.env` file with your configuration:
- Update `SECRET_KEY` with a secure random string
- Configure SMTP settings for email sending
- Adjust database credentials if needed

### 3. Start Services
```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### 4. Initialize Database
The database will be automatically initialized on first startup. If you need to run migrations manually:
```bash
docker-compose exec backend alembic upgrade head
```

### 5. Access the Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## Development Setup

### Backend Development
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
cp .env.example .env

# Run database migrations
alembic upgrade head

# Start development server
uvicorn main:app --reload
```

### Frontend Development
```bash
cd frontend

# Install dependencies
npm install
# or
yarn install

# Start development server
npm run dev
# or
yarn dev
```

## Docker Services

The application consists of the following services:

- **postgres** - PostgreSQL database
- **redis** - Redis for caching and message broker
- **backend** - FastAPI application server
- **celery-worker** - Background task processor
- **celery-beat** - Task scheduler
- **frontend** - Next.js application

## API Documentation

Once the backend is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Environment Variables

### Backend (.env)
```env
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/mailcourier

# Redis
REDIS_URL=redis://localhost:6379/0

# JWT
SECRET_KEY=your-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Email (SMTP)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_USE_TLS=true
FROM_EMAIL=your-email@gmail.com
FROM_NAME=MailCourier
```

### Frontend (.env.local)
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_APP_NAME=MailCourier
```

## Production Deployment

### 1. Security Considerations
- Change default passwords and secret keys
- Use environment-specific configuration
- Enable HTTPS with reverse proxy (nginx/traefik)
- Configure proper CORS origins
- Set up database backups

### 2. Scaling
- Use multiple Celery workers for high email volume
- Configure Redis persistence
- Use PostgreSQL connection pooling
- Implement proper logging and monitoring

### 3. Monitoring
- Set up health checks for all services
- Monitor Celery queue lengths
- Track email delivery rates
- Monitor database performance

## Testing

### Backend Tests
```bash
cd backend
pytest tests/ -v
```

### Frontend Tests
```bash
cd frontend
npm test
# or
yarn test
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions:
- Create an issue on GitHub
- Check the documentation
- Review the API documentation at `/docs`