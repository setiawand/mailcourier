# MailCourier - Python & Next.js

A modern email marketing and newsletter management platform using Python (FastAPI) backend and Next.js frontend.

## Features

- 📧 Newsletter and mailing list management
- 👥 Subscriber management with segmentation
- 📊 Campaign analytics and tracking
- 🎨 Rich email template editor
- 📱 Modern responsive dashboard
- 🔐 Authentication and authorization
- 📈 Real-time analytics
- 🚀 High performance with async Python

## Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **SQLAlchemy** - ORM for database operations
- **PostgreSQL** - Primary database
- **Redis** - Caching and session storage
- **Celery** - Background task processing
- **Pydantic** - Data validation

### Frontend
- **Next.js 14** - React framework with App Router
- **TypeScript** - Type safety
- **Tailwind CSS** - Utility-first CSS framework
- **Shadcn/ui** - Modern UI components
- **React Query** - Data fetching and caching
- **Zustand** - State management

## Project Structure

```
mailsystem/
├── backend/                 # Python FastAPI backend
│   ├── app/
│   │   ├── api/            # API routes
│   │   ├── core/           # Core configuration
│   │   ├── models/         # Database models
│   │   ├── schemas/        # Pydantic schemas
│   │   ├── services/       # Business logic
│   │   └── utils/          # Utilities
│   ├── alembic/            # Database migrations
│   ├── requirements.txt    # Python dependencies
│   └── main.py            # Application entry point
├── frontend/               # Next.js frontend
│   ├── src/
│   │   ├── app/           # App Router pages
│   │   ├── components/    # React components
│   │   ├── lib/          # Utilities and configurations
│   │   └── types/        # TypeScript types
│   ├── public/           # Static assets
│   └── package.json      # Node.js dependencies
├── docker-compose.yml      # Docker services
└── README.md              # This file
```

## Getting Started

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL 14+
- Redis 6+

### Installation

1. Clone the repository
2. Set up the backend (see backend/README.md)
3. Set up the frontend (see frontend/README.md)
4. Run with Docker Compose: `docker-compose up -d`

## License

MIT License - see LICENSE file for details.