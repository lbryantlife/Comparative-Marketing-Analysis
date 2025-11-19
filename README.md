# CMA Automation System

Comparative Market Analysis (CMA) Automation App for Texas Real Estate Agents.

## Overview

This system automates the process of generating CMAs from Excel spreadsheet templates. It provides:
- Excel file parsing and normalization
- CMA summary calculations
- PDF report generation
- Web-based UI for file upload and results display

## Architecture

- **Backend**: FastAPI (Python 3.12) + PostgreSQL + Pandas
- **Frontend**: Next.js 14 (App Router) + React 18 + TailwindCSS
- **Containerization**: Docker + docker-compose

## Quick Start

### Prerequisites

- Docker and Docker Compose installed
- (Optional) A sample CMA Excel file for testing

### Running the System

1. **Start all services:**
   ```bash
   docker-compose up --build
   ```

2. **Access the application:**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

3. **Health Check:**
   ```bash
   curl http://localhost:8000/health
   ```

### Stopping the System

```bash
docker-compose down
```

To also remove volumes (database data):
```bash
docker-compose down -v
```

## API Endpoints

- `GET /health` - Health check endpoint
- `POST /cma/parse-xlsx` - Parse CMA Excel file
- `POST /cma/summary` - Compute CMA summary
- `POST /cma/pdf` - Generate CMA PDF

See http://localhost:8000/docs for interactive API documentation.

## Excel File Format

The system expects Excel files with the following structure:
- Sheet 0 (first sheet)
- Header row with "Features" in column 0
- Column 0: Feature names
- Column 1: Subject property values
- Column 2: Sale #1 (comparable)
- Column 4: Sale #2 (comparable)
- Column 6: Sale #3 (comparable)

## Development

### Backend Development

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Development

```bash
cd frontend
npm install
npm run dev
```

## Project Structure

```
cma-automation-system/
├── backend/
│   ├── app/
│   │   ├── routers/      # API route handlers
│   │   ├── services/     # Business logic
│   │   ├── models.py     # Database models
│   │   ├── schemas.py    # Pydantic schemas
│   │   ├── database.py   # DB configuration
│   │   └── main.py       # FastAPI app
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── app/              # Next.js App Router
│   ├── components/       # React components
│   ├── styles/           # CSS/Tailwind
│   ├── Dockerfile
│   └── package.json
├── docker-compose.yml
├── PRD-CMA.md           # Product Requirements
└── ADR-001-CMA.md       # Architecture Decision Record
```

## Validation

After starting the system, validate:

1. **Health endpoint:**
   ```bash
   curl http://localhost:8000/health
   # Should return: {"status":"ok"}
   ```

2. **Frontend loads:** Navigate to http://localhost:3000

3. **Upload test:** Upload a CMA Excel file via the web UI

4. **Database tables:** Connect to Postgres and verify `cma_records` and `properties` tables exist

## Notes

- The system auto-creates database tables on startup (dev mode)
- PDF generation uses WeasyPrint (HTML to PDF)
- CMA calculations are currently stubbed for MVP (will be enhanced in future versions)

## License

Proprietary - For internal use only.

