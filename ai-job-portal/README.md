# 🤖 AI Job Apply Portal

An intelligent, fully automated job application platform that discovers, matches, and applies to jobs on your behalf.

## 🏗️ Project Structure

```
ai-job-portal/
├── frontend/                          # React.js Frontend
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   │   ├── auth/                  # Login, Register, OAuth
│   │   │   ├── dashboard/             # Main dashboard widgets
│   │   │   ├── resume/                # Resume upload & management
│   │   │   ├── jobs/                  # Job listings & matching
│   │   │   ├── tracking/              # Application tracking
│   │   │   ├── analytics/             # Charts & insights
│   │   │   └── common/                # Shared UI components
│   │   ├── pages/                     # Route-level page components
│   │   ├── store/                     # Redux Toolkit store
│   │   │   └── slices/                # State slices per feature
│   │   ├── hooks/                     # Custom React hooks
│   │   ├── services/                  # API service layer
│   │   ├── utils/                     # Helper functions
│   │   └── styles/                    # Global styles & themes
│   ├── package.json
│   ├── tailwind.config.js
│   └── vite.config.js
│
├── backend/                           # FastAPI Python Backend
│   ├── app/
│   │   ├── main.py                    # FastAPI app entry point
│   │   ├── api/
│   │   │   └── v1/
│   │   │       └── endpoints/         # Route handlers
│   │   │           ├── auth.py        # Auth endpoints
│   │   │           ├── users.py       # User management
│   │   │           ├── resumes.py     # Resume endpoints
│   │   │           ├── jobs.py        # Job endpoints
│   │   │           ├── applications.py# Application endpoints
│   │   │           └── analytics.py   # Analytics endpoints
│   │   ├── core/
│   │   │   ├── config.py              # App configuration
│   │   │   ├── security.py            # JWT & auth utilities
│   │   │   └── database.py            # DB connection & session
│   │   ├── models/                    # SQLAlchemy ORM models
│   │   │   ├── user.py
│   │   │   ├── resume.py
│   │   │   ├── job.py
│   │   │   └── application.py
│   │   ├── schemas/                   # Pydantic schemas (request/response)
│   │   │   ├── user.py
│   │   │   ├── resume.py
│   │   │   ├── job.py
│   │   │   └── application.py
│   │   ├── services/
│   │   │   ├── ai/
│   │   │   │   ├── resume_parser.py   # AI resume parsing
│   │   │   │   ├── job_matcher.py     # Job matching engine
│   │   │   │   └── cover_letter.py    # AI cover letter generator
│   │   │   ├── crawler/
│   │   │   │   ├── base_crawler.py    # Base crawler class
│   │   │   │   ├── linkedin.py        # LinkedIn job crawler
│   │   │   │   ├── indeed.py          # Indeed job crawler
│   │   │   │   └── scheduler.py       # Crawler scheduler
│   │   │   └── automation/
│   │   │       ├── auto_apply.py      # Playwright auto-apply engine
│   │   │       └── form_filler.py     # Form filling utilities
│   │   ├── middleware/
│   │   │   └── auth_middleware.py     # Auth middleware
│   │   └── utils/
│   │       ├── email.py               # Email notifications
│   │       └── file_handler.py        # File upload utilities
│   ├── migrations/                    # Alembic DB migrations
│   ├── tests/                         # pytest test suite
│   ├── requirements.txt
│   ├── .env.example
│   └── alembic.ini
│
├── docker/
│   ├── Dockerfile.frontend
│   ├── Dockerfile.backend
│   └── nginx.conf
├── docker-compose.yml
├── docker-compose.prod.yml
├── .github/
│   └── workflows/
│       └── ci-cd.yml                  # GitHub Actions CI/CD
└── README.md
```

---

## 🚀 Quick Start

### Prerequisites
- Node.js >= 18
- Python >= 3.11
- PostgreSQL >= 15
- Redis >= 7
- Docker & Docker Compose (recommended)

---

## 🐳 Option 1: Run with Docker (Recommended)

```bash
# 1. Clone the repository
git clone https://github.com/your-username/ai-job-portal.git
cd ai-job-portal

# 2. Copy environment files
cp backend/.env.example backend/.env
# Edit backend/.env with your API keys (see Environment Variables section)

# 3. Start all services
docker-compose up --build

# 4. Run database migrations (first time only)
docker-compose exec backend alembic upgrade head

# 5. Open the app
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

---

## 🛠️ Option 2: Run Locally (Development)

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate        # Linux/Mac
# venv\Scripts\activate         # Windows

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium

# Setup environment
cp .env.example .env
# Edit .env with your credentials

# Run database migrations
alembic upgrade head

# Start the backend server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start the development server
npm run dev

# App runs at http://localhost:3000
```

### Start Redis (required for job queue)

```bash
# Using Docker
docker run -d -p 6379:6379 redis:alpine

# Or install locally
sudo apt install redis-server && redis-server
```

---

## 🔑 Environment Variables

Edit `backend/.env`:

```env
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/aijobportal

# Redis
REDIS_URL=redis://localhost:6379

# Security
SECRET_KEY=your-super-secret-key-min-32-chars
ACCESS_TOKEN_EXPIRE_MINUTES=30

# OpenAI
OPENAI_API_KEY=sk-your-openai-api-key

# OAuth - Google
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret

# OAuth - LinkedIn
LINKEDIN_CLIENT_ID=your-linkedin-client-id
LINKEDIN_CLIENT_SECRET=your-linkedin-client-secret

# Email (SendGrid)
SENDGRID_API_KEY=your-sendgrid-api-key
FROM_EMAIL=noreply@yourdomain.com

# AWS S3 (file storage)
AWS_ACCESS_KEY_ID=your-aws-key
AWS_SECRET_ACCESS_KEY=your-aws-secret
AWS_BUCKET_NAME=ai-job-portal-files
AWS_REGION=us-east-1

# App
ENVIRONMENT=development
FRONTEND_URL=http://localhost:3000
```

---

## 📦 Key Dependencies

### Backend
| Package | Purpose |
|---|---|
| `fastapi` | Web framework |
| `sqlalchemy` | ORM |
| `alembic` | DB migrations |
| `pydantic` | Data validation |
| `openai` | GPT for AI features |
| `spacy` | NLP parsing |
| `sentence-transformers` | Semantic matching |
| `playwright` | Browser automation |
| `celery` | Background job queue |
| `redis` | Cache & queue broker |
| `python-jose` | JWT tokens |
| `passlib` | Password hashing |
| `boto3` | AWS S3 uploads |
| `sendgrid` | Email notifications |

### Frontend
| Package | Purpose |
|---|---|
| `react` | UI framework |
| `vite` | Build tool |
| `tailwindcss` | Styling |
| `@reduxjs/toolkit` | State management |
| `react-router-dom` | Routing |
| `axios` | HTTP client |
| `recharts` | Analytics charts |
| `react-dropzone` | File uploads |
| `react-query` | Server state |

---

## 🗺️ API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/auth/register` | User registration |
| POST | `/api/v1/auth/login` | Login (JWT) |
| GET | `/api/v1/auth/google` | Google OAuth |
| GET | `/api/v1/users/me` | Get profile |
| PUT | `/api/v1/users/me` | Update profile |
| POST | `/api/v1/resumes/upload` | Upload resume |
| GET | `/api/v1/resumes` | List resumes |
| GET | `/api/v1/jobs` | Browse jobs |
| GET | `/api/v1/jobs/matches` | AI-matched jobs |
| POST | `/api/v1/applications/apply/{job_id}` | Auto-apply |
| GET | `/api/v1/applications` | All applications |
| GET | `/api/v1/analytics/dashboard` | Analytics data |

Full interactive docs at: `http://localhost:8000/docs`

---

## 🧠 AI Matching Logic

```
Match Score = weighted sum of:
  - Skills Match:       40%
  - Experience Match:   25%
  - Education Match:    15%
  - Location Match:     10%
  - Salary Match:       10%

If score >= 85%  → Auto-apply immediately
If score 70-84%  → Queue for user approval
If score < 70%   → Save as recommendation
```

---

## 🧪 Running Tests

```bash
cd backend
pytest tests/ -v --cov=app

cd frontend
npm run test
```

---

## 📊 Architecture Overview

```
User Browser
     │
     ▼
React Frontend (Vite + Redux)
     │ REST API calls
     ▼
FastAPI Backend
  ├── Auth Service (JWT/OAuth)
  ├── Resume Parser (OpenAI + spaCy)
  ├── Job Crawler (Celery Workers)
  ├── AI Matcher (Sentence Transformers)
  ├── Auto-Apply Engine (Playwright)
  └── Notification Service (SendGrid)
     │
     ▼
PostgreSQL + Redis
```

---

## 🚢 Production Deployment

```bash
# Build and deploy production
docker-compose -f docker-compose.prod.yml up --build -d

# Scale workers
docker-compose -f docker-compose.prod.yml up --scale celery-worker=4 -d
```

---

## 📄 License

MIT License - see LICENSE for details.
