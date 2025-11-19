# ADR-001 – Technology & Architecture Decision  
## Comparative Market Analysis (CMA) Automation App  
## Version: 1.0  
## Author: Kenny  

---

## 1. ALWAYS START WITH

initialize_cma_system()  
load_reference_ADR("ADR-001.md")  
load_reference_PRD("PRD-CMA.md")  
load_reference_file("CMA TEMPLATE1.xlsx")  
load_reference_file("IABS - 2025.pdf")  

---

## 2. STACK SELECTION

list_stack_options({ layer: "frontend" })  
list_stack_options({ layer: "backend" })  
list_stack_options({ layer: "database" })  
list_stack_options({ layer: "analytics" })  
list_stack_options({ layer: "reporting" })  
list_stack_options({ layer: "ai" })  

confirm_stack_choice({
  frontend: "Next.js 14 + React 18 + TailwindCSS",
  backend: "FastAPI (Python 3.12)",
  database: "PostgreSQL 16",
  analytics: "Pandas",
  reportEngine: "WeasyPrint (HTML → PDF)",
  ai: "Ollama (local, optional), OpenAI-compatible API (future)",
  containerization: "Docker + docker-compose"
})

---

## 3. PROJECT INITIALIZATION

initialize_project({ name: "cma-automation-system" })

create_folder_structure({
  root: "cma-automation-system",
  folders: [
    "backend",
    "backend/app",
    "backend/app/routers",
    "backend/app/services",
    "frontend",
    "frontend/app",
    "frontend/components",
    "frontend/styles"
  ],
  files: [
    "ADR-001-CMA.md",
    "PRD-CMA.md",
    "DEV-STACK-CMA.md",
    "docker-compose.yml",
    "backend/requirements.txt",
    "backend/app/__init__.py",
    "backend/app/main.py",
    "backend/app/database.py",
    "backend/app/models.py",
    "backend/app/schemas.py",
    "backend/app/deps.py",
    "backend/app/routers/__init__.py",
    "backend/app/routers/health.py",
    "backend/app/routers/cma.py",
    "backend/app/services/__init__.py",
    "backend/app/services/cma_parser.py",
    "backend/app/services/cma_engine.py",
    "backend/app/services/pdf_service.py",
    "backend/Dockerfile",
    "frontend/Dockerfile",
    "frontend/package.json",
    "frontend/next.config.mjs",
    "frontend/tailwind.config.ts",
    "frontend/postcss.config.mjs",
    "frontend/app/layout.tsx",
    "frontend/app/page.tsx",
    "frontend/components/UploadForm.tsx",
    "frontend/styles/globals.css"
  ]
})

generate_env_template({
  backend: {
    DATABASE_URL: "postgresql+psycopg2://postgres:postgres@db:5432/cma_db"
  }
})

install_dependencies("backend", [
  "fastapi",
  "uvicorn[standard]",
  "sqlalchemy",
  "psycopg2-binary",
  "pydantic",
  "python-multipart",
  "pandas",
  "jinja2",
  "weasyprint"
])

initialize_nextjs_frontend({
  dir: "frontend",
  withTailwind: true
})

---

## 4. BACKEND ARCHITECTURE

define_database_engine({
  url_env: "DATABASE_URL",
  default: "postgresql+psycopg2://postgres:postgres@db:5432/cma_db",
  engine: "engine",
  session_local: "SessionLocal",
  base: "Base"
})

define_database_models({
  table_cma_records: {
    id: "UUID PK",
    agent_name: "string required",
    agent_license: "string optional",
    client_name: "string optional",
    title: "string optional",
    created_at: "timestamp default now",
    summary_json: "json optional",
    relation_properties: "one-to-many"
  },
  table_properties: {
    id: "UUID PK",
    cma_id: "UUID FK -> cma_records",
    role: "enum(subject|comp)",
    label: "string optional",
    mls_number: "string optional",
    address: "string optional",
    city: "string optional",
    state: "string optional",
    zip_code: "string optional",
    bedrooms: "int optional",
    bathrooms: "float optional",
    sqft: "int optional",
    year_built: "int optional",
    list_price: "numeric optional",
    sale_price: "numeric optional",
    price_per_sqft: "numeric optional",
    dom: "int optional",
    raw_features: "json optional",
    adjustments: "json optional"
  }
})

define_pydantic_schemas({
  ParsedProperty: {
    label: "string",
    role: "enum(subject|comp)",
    features: "dict"
  },
  ParsedCMA: {
    subject: "ParsedProperty",
    comparables: "list of ParsedProperty"
  },
  PropertyCreate: "PropertyBase",
  PropertyRead: "PropertyBase + id + cma_id",
  CMARecordCreate: {
    agent_name: "string",
    agent_license: "string optional",
    client_name: "string optional",
    title: "string optional",
    summary_json: "json optional",
    properties: "list of PropertyCreate"
  }
})

---

## 5. SERVICES

create_service("cma_parser", {
  function: "parse_cma_xlsx(file_obj)",
  steps: [
    "read Excel sheet 0",
    "find header row where column 0 == 'Features'",
    "subject column = 1",
    "sale1 column = 2",
    "sale2 column = 4",
    "sale3 column = 6",
    "for each row after header row: slugify feature name, map values",
    "construct ParsedCMA(subject, comparables)"
  ]
})

create_service("cma_engine", {
  function: "compute_cma_summary(parsed)",
  steps: [
    "compute subject_label",
    "compute num_comparables",
    "return summary stub"
  ]
})

create_service("pdf_service", {
  function: "generate_cma_pdf(summary)",
  steps: [
    "produce minimal PDF-like bytes (MVP)",
    "later use WeasyPrint"
  ]
})

---

## 6. ROUTERS & API

create_router("health", {
  prefix: "/health",
  GET: {
    path: "/",
    response: { status: "ok" }
  }
})

create_router("cma", {
  prefix: "/cma",
  POST_parse_xlsx: {
    path: "/parse-xlsx",
    input: "UploadFile",
    output: "ParsedCMA"
  },
  POST_summary: {
    path: "/summary",
    input: "ParsedCMA",
    output: "summary json"
  },
  POST_pdf: {
    path: "/pdf",
    input: "ParsedCMA",
    output: "pdf bytes hex/base64"
  }
})

---

## 7. FRONTEND ARCHITECTURE

initialize_nextjs_app({
  directory: "frontend",
  appRouter: true,
  tailwind: true
})

create_frontend_component("UploadForm", {
  fields: "xlsx upload",
  actions: [
    "POST → /cma/parse-xlsx",
    "show parsed JSON"
  ]
})

create_frontend_page("page.tsx", {
  includes: ["UploadForm"],
  centeredLayout: true
})

---

## 8. DOCKER & ENVIRONMENT

create_backend_dockerfile({
  base: "python:3.12-slim",
  workdir: "/app",
  install: ["build-essential","libpq-dev"],
  copy: ["backend"],
  expose: 8000,
  cmd: ["uvicorn","app.main:app","--host","0.0.0.0","--port","8000"]
})

create_frontend_dockerfile({
  base: "node:20-alpine",
  workdir: "/app",
  copy: ["frontend"],
  build: "npm run build",
  expose: 3000,
  cmd: ["npm","start"]
})

create_docker_compose({
  services: {
    db: {
      image: "postgres:16-alpine",
      env: {
        POSTGRES_DB: "cma_db",
        POSTGRES_USER: "postgres",
        POSTGRES_PASSWORD: "postgres"
      },
      volumes: ["db-data:/var/lib/postgresql/data"]
    },
    backend: {
      build: "./backend",
      ports: ["8000:8000"],
      env: { DATABASE_URL: "postgresql+psycopg2://postgres:postgres@db:5432/cma_db" },
      depends_on: ["db"]
    },
    frontend: {
      build: "./frontend",
      ports: ["3000:3000"],
      depends_on: ["backend"]
    }
  },
  networks: ["cma-net"],
  volumes: ["db-data"]
})

---

## 9. VALIDATION

validate_stack_choice()  
validate_env_setup()  

validate_database_connection()  
validate_table_creation(["cma_records","properties"])  

validate_api_endpoints([
  { method:"GET", path:"/health", status:200 },
  { method:"POST", path:"/cma/parse-xlsx" }
])

validate_xlsx_ingestion({
  file:"CMA TEMPLATE1.xlsx",
  expect_subject_label:"Subject",
  expect_comparables:3
})

validate_frontend_upload_flow({
  url:"http://localhost:3000",
  actions:["upload file","parse","display JSON"]
})

validate_pdf_generation({
  endpoint:"/cma/pdf",
  expect:"non-empty binary output"
})

validate_docker_compose_up({
  health:["backend /health OK", "frontend loads"]
})

---

## 10. RULES

ALWAYS validate after each build phase.  
NEVER deploy without passing baseline validations.  
ALWAYS store secrets in env vars.  
ALWAYS back up Postgres before schema changes.  
ALWAYS create a new ADR for any architectural modification.  
ALWAYS treat the spreadsheet template as the initial mapping source.

---

## 11. SUCCESS CRITERIA

CMA parsed under 5 seconds.  
PDF generated 100% reliably.  
Upload → parse → summary pipeline fully functional.  
System rebuildable using ADR-001-CMA.md + PRD-CMA.md alone.  
docker-compose up launches full stack successfully.  

---

## 12. REFERENCES

ADR-001.md  
PRD-CMA.md  
CMA TEMPLATE1.xlsx  
IABS - 2025.pdf  

