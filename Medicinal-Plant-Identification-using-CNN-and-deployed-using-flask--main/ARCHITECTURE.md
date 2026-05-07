# 🏗️ System Architecture & Technical Design

## Project Evolution: From Demo to Enterprise-Scale Application

### Current State (Phase 1)
```
┌─────────────┐
│   Browser   │
└──────┬──────┘
       │
       ▼
┌─────────────────────────┐
│   Flask Web Server      │
│  ├── Image Upload       │
│  ├── Model Inference    │
│  └── Plant Info Display │
└──────┬──────────────────┘
       │
       ▼
┌─────────────────┐
│  SQLite DB      │
│  (Local File)   │
└─────────────────┘

Statistics:
- 1 server instance
- 30 plants in database
- Single-threaded
- ~50 concurrent users max
```

---

## Future State (Phase 2-3: Enterprise Scale)

### High-Level Architecture
```
┌───────────────────────────────────────────────────────────────┐
│                         CDN (CloudFlare)                       │
│                    Static Assets, Images, Cache                │
└────┬────────────────────────────────────────────────────────┬─┘
     │                                                          │
     ▼                                                          ▼
┌──────────────────┐                              ┌──────────────────┐
│   Web Browsers   │                              │  Mobile Apps     │
│   Desktop/Mobile │                              │ (React Native)   │
└────────┬─────────┘                              └────────┬─────────┘
         │                                                 │
         └─────────────────────┬──────────────────────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │   Load Balancer      │
                    │   (Nginx/HAProxy)    │
                    └──────┬───────────────┘
                           │
            ┌──────────────┼──────────────┐
            │              │              │
            ▼              ▼              ▼
    ┌─────────────┐ ┌─────────────┐ ┌─────────────┐
    │   Server 1  │ │   Server 2  │ │   Server N  │
    │  Container  │ │  Container  │ │  Container  │
    └─────────────┘ └─────────────┘ └─────────────┘
            │              │              │
            └──────────────┼──────────────┘
                           │
            ┌──────────────┼──────────────┐
            │              │              │
            ▼              ▼              ▼
    ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
    │ PostgreSQL   │ │ Redis Cache  │ │ Elasticsearch│
    │ Primary DB   │ │ (Session)    │ │ (Full-text) │
    └──────────────┘ └──────────────┘ └──────────────┘
            │
    ┌───────┴────────┐
    │                │
    ▼                ▼
┌──────────────┐ ┌──────────────┐
│ Read Replica │ │ Read Replica │
│      DB 1    │ │      DB 2    │
└──────────────┘ └──────────────┘

Message Queue & Async Tasks:
    ┌──────────────┐
    │   Celery     │
    │  Job Queue   │
    └──────────────┘
            │
    ┌───────┴──────────┐
    ▼                  ▼
┌──────────────┐  ┌──────────────┐
│   Workers 1  │  │   Workers N  │
│  Background  │  │  Background  │
│    Tasks     │  │    Tasks     │
└──────────────┘  └──────────────┘
```

---

## Component Architecture

### 1. Frontend Layer

```
Frontend Architecture:
├── Web Interface
│   ├── HTML5 Templates
│   ├── CSS3 (Responsive, Dark Mode)
│   ├── JavaScript (ES6+)
│   └── Bootstrap 5 Framework
├── Progressive Web App
│   ├── Service Workers
│   ├── Offline Functionality
│   ├── Push Notifications
│   └── App Manifest
└── Mobile App (Future)
    ├── React Native
    ├── Native Camera Access
    ├── Local Storage
    └── Push Notifications
```

### 2. API Layer

```
REST API Architecture:
├── Authentication Endpoints
│   ├── POST /api/auth/register
│   ├── POST /api/auth/login
│   ├── POST /api/auth/logout
│   └── POST /api/auth/refresh-token
├── Plant Endpoints
│   ├── GET /api/plants
│   ├── GET /api/plants/<id>
│   ├── GET /api/plants/search
│   ├── GET /api/plants/categories
│   └── POST /api/plants (admin)
├── Identification Endpoints
│   ├── POST /api/predict
│   ├── GET /api/identifications
│   ├── GET /api/identifications/<id>
│   └── POST /api/identifications/<id>/feedback
├── User Endpoints
│   ├── GET /api/users/profile
│   ├── PUT /api/users/profile
│   ├── GET /api/users/history
│   └── POST /api/users/preferences
└── Statistics Endpoints
    ├── GET /api/stats/overview
    ├── GET /api/stats/plants
    └── GET /api/stats/user-activity
```

### 3. Application Layer

```
Flask Application Architecture:
├── Core Modules
│   ├── app.py (Main entry point)
│   ├── config.py (Configuration)
│   ├── models.py (Database models)
│   └── extensions.py (Extensions init)
├── Routes
│   ├── auth_routes.py (Authentication)
│   ├── api_routes.py (API endpoints)
│   ├── web_routes.py (Web pages)
│   └── admin_routes.py (Admin panel)
├── Services
│   ├── ml_service.py (Model inference)
│   ├── plant_service.py (Plant data)
│   ├── user_service.py (User management)
│   └── image_service.py (Image processing)
├── Utilities
│   ├── decorators.py (Custom decorators)
│   ├── validators.py (Input validation)
│   ├── errors.py (Error handling)
│   └── helpers.py (Helper functions)
└── Tasks (Celery)
    ├── pdf_generation.py
    ├── email_notifications.py
    ├── image_processing.py
    └── analytics.py
```

### 4. Database Layer

```
Database Architecture:
├── PostgreSQL (Primary)
│   ├── User Tables
│   │   ├── users
│   │   ├── user_preferences
│   │   └── user_sessions
│   ├── Plant Tables
│   │   ├── plants
│   │   ├── plant_properties
│   │   ├── plant_images
│   │   └── plant_reviews
│   ├── Identification Tables
│   │   ├── identifications
│   │   ├── identification_feedback
│   │   └── identification_history
│   └── Analytics Tables
│       ├── user_activity
│       └── plant_statistics
├── Read Replicas
│   └── For query scaling
├── Redis Cache
│   ├── Session storage
│   ├── Query cache
│   └── Rate limiting
└── Elasticsearch
    ├── Full-text search
    └── Log aggregation
```

### 5. Machine Learning Layer

```
ML Service Architecture:
├── Model Management
│   ├── TensorFlow/Keras models
│   ├── Model versioning
│   ├── A/B testing
│   └── Model monitoring
├── Inference Pipeline
│   ├── Image preprocessing
│   ├── Model inference
│   ├── Post-processing
│   └── Confidence scoring
├── Model Improvement
│   ├── Retraining pipeline
│   ├── Data collection
│   ├── Validation metrics
│   └── Continuous integration
└── Monitoring
    ├── Prediction accuracy
    ├── Inference latency
    ├── Resource usage
    └── Error tracking
```

### 6. Storage Layer

```
File Storage:
├── Local Storage (Development)
│   └── static/uploads/
├── S3 (AWS)
│   ├── User uploads
│   ├── Plant images
│   ├── Generated PDFs
│   └── Model files
└── CDN
    ├── Static assets
    ├── CSS/JS files
    └── Cached content
```

### 7. Security Layer

```
Security Architecture:
├── Authentication
│   ├── JWT tokens
│   ├── OAuth2 providers
│   └── 2FA/MFA
├── Authorization
│   ├── Role-based access (RBAC)
│   ├── Permission checks
│   └── API key management
├── Data Protection
│   ├── Encryption at rest
│   ├── Encryption in transit (TLS)
│   ├── Password hashing
│   └── Sensitive data masking
├── Network Security
│   ├── Firewall rules
│   ├── DDoS protection
│   ├── Rate limiting
│   └── CORS policies
└── Compliance
    ├── GDPR compliance
    ├── HIPAA (if medical)
    ├── Data retention policies
    └── Audit logging
```

### 8. Monitoring & Analytics Layer

```
Monitoring Architecture:
├── Application Monitoring
│   ├── Error tracking (Sentry)
│   ├── Performance monitoring (New Relic)
│   ├── Uptime monitoring
│   └── Log aggregation (ELK)
├── Infrastructure Monitoring
│   ├── Server metrics
│   ├── Database metrics
│   ├── Cache metrics
│   └── Network metrics
├── Business Analytics
│   ├── User engagement
│   ├── Plant popularity
│   ├── Feature usage
│   └── Revenue metrics
└── Alerting
    ├── Error alerts
    ├── Performance alerts
    ├── Uptime alerts
    └── Security alerts
```

---

## Data Flow Diagram

### Plant Identification Flow
```
1. User Upload Image
   └─ Browser
      └─ API: POST /api/predict
         └─ Flask App
            ├─ Validate file
            ├─ Save to storage
            └─ Image Service
               ├─ Preprocess image
               └─ ML Service
                  ├─ Load model
                  ├─ Run inference
                  └─ Get prediction
                     └─ Database Service
                        ├─ Lookup plant info
                        └─ Create identification record
                           └─ Cache result
                              └─ Return JSON response
                                 └─ Browser
                                    └─ Display results

Time: ~2-3 seconds
```

### User Registration Flow
```
1. User clicks Register
   └─ Register Form
      └─ Validation (Client-side)
         └─ API: POST /api/auth/register
            └─ Flask App
               ├─ Validation (Server-side)
               ├─ Hash password
               ├─ Create user record
               ├─ Database
               └─ Send verification email
                  ├─ Email Service
                  └─ Queue task (Celery)
                     └─ Background worker
                        └─ Send email
                           └─ Return success
                              └─ Browser
                                 └─ Redirect to login

Time: ~1 second (async email)
```

### Search & Filter Flow
```
1. User enters search query
   └─ Search input
      └─ Debounced API call
         └─ API: GET /api/plants/search?q=...
            └─ Flask App
               ├─ Check cache (Redis)
               ├─ If miss:
               │  └─ Query database (Elasticsearch)
               │     ├─ Match plant names
               │     ├─ Match properties
               │     └─ Match benefits
               └─ Cache result
                  └─ Return JSON
                     └─ Browser
                        └─ Display results

Time: ~200-500ms (cached) / ~1-2s (first query)
```

---

## Scalability Considerations

### Horizontal Scaling
- Stateless application servers
- Session stored in Redis
- Database read replicas
- Message queue for async tasks
- Load balancing (round-robin, least-connections)

### Vertical Scaling
- Increase server resources (CPU, RAM)
- Upgrade database tier
- Increase cache capacity
- Use faster storage (SSD)

### Caching Strategy
```
Level 1: Browser Cache
├─ Static assets (1 year)
├─ API responses (5 minutes)
└─ Images (30 days)

Level 2: CDN Cache (CloudFlare)
├─ Static assets
├─ API responses
└─ Images

Level 3: Redis Cache (Server-side)
├─ User sessions (24 hours)
├─ Plant data (7 days)
├─ Search results (1 hour)
└─ User history (1 day)

Level 4: Database Query Cache
├─ ORM-level caching
├─ Query result caching
└─ Indexed searches
```

---

## Performance Targets

| Metric | Target | Current |
|--------|--------|---------|
| Page Load Time | <2s | ~1s |
| API Response | <500ms | ~300ms |
| Image Upload | <5s | ~3s |
| Search Query | <1s | N/A |
| Database Query | <100ms | ~50ms |
| Concurrent Users | 10,000+ | 50 |
| Uptime | 99.9% | 100% (demo) |
| Model Inference | <1s | ~0.5s |

---

## Technology Stack Summary

### Frontend
- HTML5, CSS3, JavaScript (ES6+)
- Bootstrap 5
- Axios (HTTP client)
- Chart.js (Analytics)
- Cropperjs (Image cropping)

### Backend
- Flask 2.3+
- Python 3.10+
- SQLAlchemy (ORM)
- Marshmallow (Serialization)
- Celery (Task queue)

### Database
- PostgreSQL 15
- Redis 7
- Elasticsearch 8

### ML/AI
- TensorFlow 2.14
- Keras
- OpenCV
- NumPy

### DevOps
- Docker & Docker Compose
- Kubernetes (optional)
- GitHub Actions (CI/CD)
- AWS/GCP/Azure

### Monitoring
- Sentry (Error tracking)
- New Relic (Performance)
- CloudFlare Analytics
- Custom dashboards

---

## Cost Optimization

### Development
- Free tier services (GitHub, Firebase)
- SQLite for local development
- Docker for consistency

### Production (Startup Phase)
- AWS/GCP free tier + paid services
- Managed PostgreSQL ($50/mo)
- Redis cache ($20/mo)
- CDN with free tier ($0-50/mo)
- Single app server ($100/mo)

### Production (Scale Phase)
- 3+ app servers ($300/mo)
- Managed PostgreSQL with replicas ($200/mo)
- Redis cluster ($100/mo)
- Full CDN ($100/mo)
- Monitoring + logging ($100/mo)
- **Total: ~$800/mo** for 10,000+ users

---

## Conclusion

This architecture provides:
- ✅ Scalability to millions of users
- ✅ High availability and reliability
- ✅ Security and compliance
- ✅ Performance and responsiveness
- ✅ Cost efficiency at scale

The phased approach allows gradual scaling without premature optimization.

