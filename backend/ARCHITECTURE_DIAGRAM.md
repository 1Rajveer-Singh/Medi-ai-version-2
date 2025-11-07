# 🏗️ Meadi-AI System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          FRONTEND (React + Vite)                            │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐        │
│  │Dashboard │ │ Patients │ │ Analyze  │ │ Reports  │ │ Settings │        │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘        │
│       │            │            │            │            │                 │
│       └────────────┴────────────┴────────────┴────────────┘                │
│                                  │                                          │
│                            HTTP/REST API                                    │
│                            WebSocket (Real-time)                            │
└─────────────────────────────────┬───────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                        BACKEND API (FastAPI)                                │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  Routers Layer                                                      │   │
│  │  • patients.py      → Patient CRUD operations                      │   │
│  │  • analysis.py      → AI analysis jobs                             │   │
│  │  • reports.py       → PDF generation & management                  │   │
│  │  • insights.py      → Analytics & trends                           │   │
│  │  • safety.py        → Drug interactions & alerts                   │   │
│  │  • notifications.py → Real-time notifications                      │   │
│  │  • agents.py        → Multi-agent AI coordination                  │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  Middleware Layer                                                   │   │
│  │  • Authentication (JWT)  • Rate Limiting   • CORS                  │   │
│  │  • Request Logging       • Error Handling  • Validation            │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
└─────────────────┬────────────────┬──────────────────┬──────────────────────┘
                  │                │                  │
                  ▼                ▼                  ▼
┌─────────────────────┐ ┌──────────────────┐ ┌────────────────────┐
│   PostgreSQL 16     │ │   Redis 7.2      │ │  Elasticsearch 8   │
│   (Primary DB)      │ │   (Cache/Queue)  │ │  (Search Engine)   │
├─────────────────────┤ ├──────────────────┤ ├────────────────────┤
│ 📊 Tables:          │ │ 🔴 DB 0: Cache   │ │ 🔍 Indices:        │
│ • patients          │ │ • Patient data   │ │ • patients_search  │
│ • medical_records   │ │ • Report lists   │ │ • records_search   │
│ • analysis_jobs     │ │ • Search results │ │ • reports_search   │
│ • reports           │ │                  │ │ • jobs_search      │
│ • imaging_studies   │ │ 🔴 DB 1: Broker  │ │                    │
│ • notifications     │ │ • Celery tasks   │ │ ⚡ Features:       │
│ • audit_logs        │ │ • Job queue      │ │ • Full-text search │
│ • system_metrics    │ │                  │ │ • Autocomplete     │
│                     │ │ 🔴 DB 2: Results │ │ • Fuzzy matching   │
│ 📈 Features:        │ │ • Task results   │ │ • Aggregations     │
│ • 40+ indexes       │ │ • Job status     │ │                    │
│ • Full-text search  │ │                  │ │ 🎯 Performance:    │
│ • Triggers          │ │ ⚡ Performance:   │ │ • <50ms queries    │
│ • Views             │ │ • <1ms reads     │ │ • Sharding ready   │
│                     │ │ • 80%+ hit rate  │ │                    │
│ 🎯 Performance:     │ │ • AOF persist    │ │                    │
│ • <50ms queries     │ │                  │ │                    │
│ • Connection pool   │ │                  │ │                    │
└──────────┬──────────┘ └──────────┬───────┘ └──────────┬─────────┘
           │                       │                     │
           │                       │                     │
           └───────────────────────┴─────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                        CELERY TASK QUEUE                                    │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  Celery Workers (4 concurrent)                                      │   │
│  │  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────────┐  │   │
│  │  │ Image Agent  │ │  Drug Agent  │ │Clinical Agent│ │History   │  │   │
│  │  │ (MONAI)      │ │(Interactions)│ │  (Decision)  │ │Synthesis │  │   │
│  │  └──────────────┘ └──────────────┘ └──────────────┘ └──────────┘  │   │
│  │                                                                     │   │
│  │  🔄 Task Types:                                                     │   │
│  │  • Image Analysis (CT, MRI, X-Ray)                                 │   │
│  │  • Drug Interaction Checking                                       │   │
│  │  • Clinical Decision Support                                       │   │
│  │  • Medical History Synthesis                                       │   │
│  │  • Precision Medicine Recommendations                              │   │
│  │  • Research Literature Analysis                                    │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  Celery Beat (Scheduler)                                            │   │
│  │  • Cleanup old reports (daily)                                      │   │
│  │  • Generate analytics reports (weekly)                              │   │
│  │  • System health checks (hourly)                                    │   │
│  │  • Backup triggers (nightly)                                        │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                         FILE STORAGE                                        │
│  ┌──────────────────────┐  ┌──────────────────────┐                        │
│  │   Output Folder      │  │   DATA Folder        │                        │
│  │   (Generated PDFs)   │  │   (DICOM Files)      │                        │
│  │                      │  │                      │                        │
│  │  • Patient reports   │  │  • Medical images    │                        │
│  │  • Analysis results  │  │  • DICOM studies     │                        │
│  │  • PDF documents     │  │  • Raw uploads       │                        │
│  │  • Metadata JSON     │  │  • Preprocessing     │                        │
│  └──────────────────────┘  └──────────────────────┘                        │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                      MONITORING & MANAGEMENT                                │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐      │
│  │   Flower    │  │   Kibana    │  │  PgAdmin    │  │   API Docs  │      │
│  │  :5555      │  │   :5601     │  │   :5050     │  │   :8000/docs│      │
│  ├─────────────┤  ├─────────────┤  ├─────────────┤  ├─────────────┤      │
│  │ Celery Task │  │Elasticsearch│  │ PostgreSQL  │  │   Swagger   │      │
│  │ Monitoring  │  │   Queries   │  │  Database   │  │   OpenAPI   │      │
│  │             │  │  Visualize  │  │ Management  │  │ Interactive │      │
│  │ • Tasks     │  │             │  │             │  │  Testing    │      │
│  │ • Workers   │  │ • Indices   │  │ • Tables    │  │             │      │
│  │ • Stats     │  │ • Search    │  │ • Queries   │  │             │      │
│  │ • History   │  │ • Dashboard │  │ • Backup    │  │             │      │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘      │
└─────────────────────────────────────────────────────────────────────────────┘

═══════════════════════════════════════════════════════════════════════════════
                            DATA FLOW EXAMPLE
═══════════════════════════════════════════════════════════════════════════════

1. USER ACTION: Click "Analyze" button on AnalyzePage
   └─→ Frontend sends POST to /api/v1/analysis/start
       └─→ Backend API receives request
           └─→ Validates input with Pydantic
               └─→ Creates analysis_jobs record in PostgreSQL
                   └─→ Pushes task to Redis queue (DB 1)
                       └─→ Returns job_id to frontend
                           
2. BACKGROUND PROCESSING: Celery worker picks up task
   └─→ Reads job details from PostgreSQL
       └─→ Loads DICOM files from DATA folder
           └─→ Executes AI agent (MONAI, Drug Check, etc.)
               └─→ Updates progress in Redis (0% → 100%)
                   └─→ Stores results in PostgreSQL (JSONB)
                       └─→ Indexes results in Elasticsearch
                           └─→ Sends notification via WebSocket
                           
3. REPORT GENERATION: User clicks "Save to Output"
   └─→ Frontend sends POST to /api/v1/reports/generate-pdf
       └─→ Backend generates PDF with reportlab
           └─→ Saves PDF to Output folder
               └─→ Creates reports record in PostgreSQL
                   └─→ Updates metadata JSON
                       └─→ Returns report_id
                       
4. REPORT VIEWING: User opens ReportsPage
   └─→ Frontend sends GET to /api/v1/reports/list
       └─→ Backend checks Redis cache (Key: cache:reports:list)
           ├─→ Cache HIT: Return cached data (< 1ms)
           └─→ Cache MISS: Query PostgreSQL
               └─→ Store in Redis with 2-min TTL
                   └─→ Return report list

5. SEARCH: User searches for "diabetes"
   └─→ Frontend sends GET to /api/v1/reports/search?q=diabetes
       └─→ Backend queries Elasticsearch
           └─→ Full-text search across all reports
               └─→ Returns ranked results with highlights
                   └─→ Frontend displays in <100ms

═══════════════════════════════════════════════════════════════════════════════
                          SCALABILITY & PERFORMANCE
═══════════════════════════════════════════════════════════════════════════════

📊 CURRENT CAPACITY:
• Concurrent Users: 1,000+
• Requests per Second: 500+
• Database Connections: 20 (pooled)
• Celery Workers: 4 concurrent
• Redis Memory: 512MB (allkeys-lru)
• Elasticsearch Memory: 1GB

🚀 SCALING STRATEGIES:
• Horizontal: Add more Celery workers
• Vertical: Increase container resources
• Database: Read replicas for reports
• Cache: Redis cluster for high availability
• Search: Elasticsearch cluster (3+ nodes)

⚡ PERFORMANCE TARGETS:
• API Response: <200ms (95th percentile)
• Database Query: <50ms (average)
• Cache Hit Rate: >80%
• Search Query: <50ms
• Analysis Job: <5 minutes (average)
• Report Generation: <10 seconds

═══════════════════════════════════════════════════════════════════════════════
                          DEPLOYMENT TOPOLOGY
═══════════════════════════════════════════════════════════════════════════════

DEVELOPMENT (Current):
┌──────────────────────────────────────┐
│  Docker Compose (Single Host)        │
│  • All services on localhost         │
│  • Shared volumes                    │
│  • Development credentials           │
└──────────────────────────────────────┘

PRODUCTION (Future):
┌──────────────────────────────────────┐
│  Load Balancer (NGINX)               │
│          │                            │
│  ┌───────┴───────┐                   │
│  ▼               ▼                    │
│  Backend 1    Backend 2               │
│  (API)        (API)                   │
│          │                            │
│  ┌───────┴───────┬───────────┐       │
│  ▼               ▼           ▼        │
│  PostgreSQL   Redis Cluster  ES Cluster│
│  (Primary +   (3 nodes)      (3 nodes) │
│   Replicas)                            │
└──────────────────────────────────────┘

═══════════════════════════════════════════════════════════════════════════════
