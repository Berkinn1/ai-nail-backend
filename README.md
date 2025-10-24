# 🔧 Backend API - AI Nail Measurement

FastAPI backend for AI-powered nail measurement system.

## 🚀 Quick Start

### 1. Setup Virtual Environment

```bash
cd backend
python -m venv venv

# Activate virtual environment
# macOS/Linux:
source venv/bin/activate

# Windows:
venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` file with your credentials:
- Database URL
- Roboflow API key
- AWS credentials
- JWT secret key

### 4. Setup Database

```bash
# If using PostgreSQL locally
createdb naildb

# Or use Supabase/Cloud PostgreSQL
# Update DATABASE_URL in .env accordingly
```

### 5. Run Development Server

```bash
# Option 1: Using uvicorn directly
uvicorn app.main:app --reload

# Option 2: Using Python
python -m app.main

# Option 3: Using the run script (coming soon)
# python run.py
```

Server will start at: **http://localhost:8000**

## 📚 API Documentation

Once the server is running:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🗂️ Project Structure

```
backend/
├── app/
│   ├── __init__.py          # Package initialization
│   ├── main.py              # FastAPI app & startup
│   ├── config.py            # Configuration settings
│   ├── database.py          # Database connection
│   │
│   ├── api/                 # API endpoints
│   │   ├── __init__.py
│   │   ├── auth.py          # Authentication endpoints
│   │   ├── upload.py        # Photo upload
│   │   ├── analysis.py      # AI analysis
│   │   └── admin.py         # Admin operations
│   │
│   ├── models/              # Database models
│   │   ├── __init__.py
│   │   ├── user.py          # User model
│   │   ├── photo.py         # Photo model
│   │   ├── analysis.py      # Analysis model
│   │   └── measurement.py   # Measurement model
│   │
│   ├── services/            # Business logic
│   │   ├── __init__.py
│   │   ├── roboflow_service.py   # Roboflow integration
│   │   ├── s3_service.py         # AWS S3 operations
│   │   ├── measurement_service.py # Coin detection & measurement
│   │   └── auth_service.py       # Authentication logic
│   │
│   └── utils/               # Utility functions
│       ├── __init__.py
│       └── helpers.py
│
├── tests/                   # Tests
│   ├── __init__.py
│   └── test_api.py
│
├── alembic/                 # Database migrations (coming soon)
├── requirements.txt         # Python dependencies
├── .env.example            # Environment variables template
└── README.md               # This file
```

## 🔑 Environment Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://user:pass@localhost/naildb` |
| `ROBOFLOW_API_KEY` | Roboflow API key | `abc123...` |
| `ROBOFLOW_WORKSPACE` | Roboflow workspace name | `your-workspace` |
| `ROBOFLOW_PROJECT` | Roboflow project name | `nail-segmentation-v1` |
| `AWS_ACCESS_KEY_ID` | AWS access key | `AKIA...` |
| `AWS_SECRET_ACCESS_KEY` | AWS secret key | `xxx...` |
| `S3_BUCKET_NAME` | S3 bucket for photos | `nail-photos-prod` |
| `JWT_SECRET_KEY` | JWT signing key | `super-secret-key` |

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test file
pytest tests/test_api.py
```

## 📡 API Endpoints (Planned)

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login
- `GET /api/auth/me` - Get current user

### Upload
- `POST /api/upload/photo` - Upload nail photo

### Analysis
- `GET /api/analysis/list` - List all analyses
- `GET /api/analysis/{id}` - Get analysis details
- `POST /api/analysis/{photo_id}` - Analyze photo
- `PATCH /api/analysis/{id}/correct` - Submit corrections

### Admin
- `GET /api/admin/stats` - System statistics
- `POST /api/admin/retrain` - Trigger model retraining
- `GET /api/admin/training-data` - Get training data queue

## 🔧 Development

### Adding a New Endpoint

1. Create route in appropriate `app/api/*.py` file
2. Add business logic in `app/services/`
3. Update tests in `tests/`
4. Update this README

### Database Migrations

```bash
# Create new migration
alembic revision --autogenerate -m "Add new table"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

## 🐛 Debugging

### Enable SQL Query Logging

In `.env`:
```
DEBUG=True
```

This will print all SQL queries to console.

### Test Roboflow Connection

```python
from app.services.roboflow_service import RoboflowService

service = RoboflowService()
result = service.predict_nails("path/to/test/image.jpg")
print(result)
```

### Test S3 Upload

```python
from app.services.s3_service import S3Service

service = S3Service()
# Test upload
```

## 📦 Dependencies

### Core
- **FastAPI**: Modern web framework
- **Uvicorn**: ASGI server
- **SQLAlchemy**: ORM
- **Pydantic**: Data validation

### AI/ML
- **Roboflow**: AI model platform
- **OpenCV**: Image processing
- **Pillow**: Image manipulation

### Cloud
- **Boto3**: AWS SDK for S3

### Auth
- **python-jose**: JWT tokens
- **passlib**: Password hashing

## 🚀 Deployment

### Using Docker (Coming Soon)

```bash
docker build -t nail-measurement-api .
docker run -p 8000:8000 nail-measurement-api
```

### Using Render.com

1. Connect GitHub repository
2. Select "Web Service"
3. Build command: `pip install -r requirements.txt`
4. Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Add environment variables

## 📞 Support

For issues, check:
1. Environment variables are correct
2. Database is running
3. Required services (Roboflow, AWS) are accessible
4. Python version is 3.9+

## 🔄 Next Steps

- [ ] Implement authentication endpoints
- [ ] Create database models
- [ ] Implement Roboflow service
- [ ] Add S3 upload service
- [ ] Create analysis endpoints
- [ ] Add tests
- [ ] Setup database migrations

---

**Status**: Initial Setup
**Version**: 0.1.0
**Last Updated**: 2025-10-23
