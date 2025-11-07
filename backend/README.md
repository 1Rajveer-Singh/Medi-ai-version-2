# Meadi-AI Backend - Patient Management System

FastAPI-based backend for managing patient records with auto-generated Medical Record Numbers (MRN) and comprehensive CRUD operations.

## Features

✅ **Auto-Generated MRN System**
- Unique Medical Record Number generation (Format: `MRN-YYYY-XXXXXXXXX`)
- Duplicate detection and validation
- Collision-resistant generation algorithm

✅ **Complete Patient Management**
- Create, Read, Update, Delete (CRUD) operations
- Nested patient data structure matching frontend form
- Soft delete with status management (active/inactive/archived)

✅ **Advanced Querying**
- Server-side pagination (10 records per page)
- Full-text search across name, email, phone, MRN
- Status filtering (all, active, inactive, archived)
- Sorting by creation date

✅ **Database Support**
- SQLite (default, no setup required)
- PostgreSQL (production-ready)
- Async SQLAlchemy with modern Python syntax

✅ **API Documentation**
- Auto-generated OpenAPI/Swagger UI
- Interactive API testing interface
- Request/response schemas with validation

## Quick Start

### 1. Installation

```powershell
# Navigate to backend directory
cd c:\Users\rkste\Desktop\Meadi-ai\backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

Create `.env` file (copy from `.env.example`):

```powershell
cp .env.example .env
```

Edit `.env` with your settings:
```env
DATABASE_URL=sqlite+aiosqlite:///./meadi.db
API_V1_PREFIX=/api/v1
PROJECT_NAME=Meadi-AI
PORT=8000
BACKEND_CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

### 3. Run Server

```powershell
# Development mode (auto-reload enabled)
python main.py

# OR using uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Server will start at: **http://localhost:8000**

### 4. Access API Documentation

- **Swagger UI**: http://localhost:8000/api/v1/docs
- **ReDoc**: http://localhost:8000/api/v1/redoc
- **Health Check**: http://localhost:8000/health

## API Endpoints

### Patient Management

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/patients/generate-mrn` | Generate unique MRN |
| `GET` | `/api/v1/patients` | Get paginated patient list |
| `GET` | `/api/v1/patients/{id}` | Get single patient |
| `POST` | `/api/v1/patients` | Create new patient |
| `PUT` | `/api/v1/patients/{id}` | Update patient |
| `DELETE` | `/api/v1/patients/{id}` | Archive patient (soft delete) |
| `GET` | `/api/v1/patients/search/` | Search patients |

### Query Parameters

**Pagination & Filtering** (`GET /api/v1/patients`):
- `page` (int, default: 1) - Page number
- `limit` (int, default: 10, max: 100) - Items per page
- `filter` (string) - Status filter: `all`, `active`, `inactive`, `archived`
- `search` (string) - Search term for name/email/phone/MRN

**Search** (`GET /api/v1/patients/search/`):
- `q` (string, required) - Search query
- `page` (int, default: 1)
- `limit` (int, default: 10)

## Patient Data Structure

```json
{
  "mrn": "MRN-2025-123456789",
  "basic_information": {
    "first_name": "John",
    "last_name": "Doe",
    "date_of_birth": "1990-01-15",
    "blood_type": "O+",
    "allergies": "Penicillin"
  },
  "identity_documents": {
    "identity_type": "Passport",
    "identity_number": "X12345678",
    "identity_expiry": "2030-12-31"
  },
  "contact_information": {
    "email": "john.doe@example.com",
    "phone": "+1234567890",
    "address": "123 Main St",
    "city": "New York",
    "state": "NY",
    "zip_code": "10001",
    "country": "USA"
  },
  "emergency_contact": {
    "name": "Jane Doe",
    "relationship": "Spouse",
    "phone": "+1234567891",
    "email": "jane.doe@example.com"
  },
  "insurance_information": {
    "provider": "Health Insurance Co.",
    "policy_number": "POL123456",
    "group_number": "GRP789",
    "expiry": "2025-12-31"
  },
  "previous_hospital_information": {
    "hospital_name": "City Hospital",
    "city": "Boston",
    "state": "MA",
    "previous_mrn": "OLD-MRN-12345"
  },
  "consent_information": {
    "treatment_consent": true,
    "data_sharing_consent": true,
    "research_consent": false
  }
}
```

## Database Schema

**Patients Table** (`patients`):
- Auto-increment primary key (`id`)
- Unique MRN with index
- All nested form fields as flat columns
- JSON column for additional flexible data
- Status field (active/inactive/archived)
- Timestamps (created_at, updated_at)
- Full-text search indexes on name, email, phone, MRN

## Testing API

### Generate MRN
```powershell
curl -X POST http://localhost:8000/api/v1/patients/generate-mrn
```

### Create Patient
```powershell
curl -X POST http://localhost:8000/api/v1/patients `
  -H "Content-Type: application/json" `
  -d '{
    "basic_information": {
      "first_name": "John",
      "last_name": "Doe",
      "date_of_birth": "1990-01-15"
    }
  }'
```

### Get Patients (Page 1)
```powershell
curl "http://localhost:8000/api/v1/patients?page=1&limit=10&filter=active"
```

### Search Patients
```powershell
curl "http://localhost:8000/api/v1/patients/search/?q=john&page=1&limit=10"
```

## Database Migration (PostgreSQL)

To use PostgreSQL instead of SQLite:

1. Install PostgreSQL
2. Create database: `createdb meadi_db`
3. Update `.env`:
   ```env
   DATABASE_URL=postgresql+asyncpg://user:password@localhost/meadi_db
   ```
4. Install asyncpg: `pip install asyncpg`
5. Restart server (tables auto-created)

## Production Deployment

### Using Gunicorn + Uvicorn Workers

```powershell
pip install gunicorn
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Environment Variables (Production)
```env
DATABASE_URL=postgresql+asyncpg://prod_user:secure_password@db.example.com/meadi_prod
SECRET_KEY=your-super-secret-production-key-here
BACKEND_CORS_ORIGINS=https://meadi.example.com,https://app.meadi.com
```

## Architecture

```
backend/
├── main.py                 # FastAPI app initialization
├── database.py             # Async SQLAlchemy setup
├── requirements.txt        # Python dependencies
├── .env                    # Environment configuration
├── models/                 # SQLAlchemy models
│   ├── __init__.py
│   └── patient.py         # Patient database model
├── schemas/                # Pydantic schemas
│   ├── __init__.py
│   └── patient.py         # Request/response validation
└── routers/                # API endpoints
    ├── __init__.py
    └── patients.py        # Patient CRUD operations
```

## Key Features Explained

### MRN Generation
- **Format**: `MRN-YYYY-XXXXXXXXX` (Year + 9 random digits)
- **Uniqueness**: Database query check before returning
- **Collision Handling**: Max 10 attempts with different random sequences

### Pagination
- **Server-side**: Efficient database queries with OFFSET/LIMIT
- **Response includes**: `total`, `page`, `limit`, `total_pages`
- **Default**: 10 records per page, max 100

### Search
- **Case-insensitive**: Uses SQL `ILIKE` for PostgreSQL, `LIKE` for SQLite
- **Multi-field**: Searches across first_name, last_name, email, phone, MRN
- **Partial matching**: Finds "john" in "Johnson"

### Soft Delete
- DELETE endpoint sets `status = 'archived'`
- Records remain in database for audit trail
- Excluded from default queries (filter != 'archived')

## Troubleshooting

### Database locked (SQLite)
- Close other connections to `meadi.db`
- Restart the server

### CORS errors
- Check `BACKEND_CORS_ORIGINS` in `.env`
- Must include frontend URL (e.g., `http://localhost:5173`)

### Port already in use
- Change `PORT` in `.env`
- Or kill process: `netstat -ano | findstr :8000` then `taskkill /PID <PID> /F`

## License

MIT License - See LICENSE file for details

## Support

For issues or questions, please contact the development team or open an issue in the repository.
