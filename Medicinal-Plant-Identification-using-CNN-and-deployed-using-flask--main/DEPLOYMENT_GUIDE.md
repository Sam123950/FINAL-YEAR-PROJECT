# 🚀 Deployment & Scaling Guide

## Overview
This guide covers deployment options for scaling the Medicinal Plant Identification system from a local demo to a production-grade web application serving thousands of users.

---

## 1. Local Development Setup

### Prerequisites
```bash
Python 3.8+
pip
Virtual Environment
SQLite (included with Python)
```

### Setup Instructions
```bash
# Clone/navigate to project
cd medicinal-plant-app

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Initialize database
python
>>> from app_enhanced import app, db
>>> with app.app_context():
>>>     db.create_all()
>>> exit()

# Run development server
python app_enhanced.py
```

---

## 2. Docker Containerization

### Dockerfile
```dockerfile
FROM python:3.10-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Expose port
EXPOSE 5000

# Run application
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app_enhanced:app"]
```

### Docker Compose
```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=production
      - DATABASE_URL=postgresql://user:password@db:5432/medicinal_plants
    depends_on:
      - db
    volumes:
      - ./static:/app/static
      - ./uploads:/app/uploads

  db:
    image: postgres:15
    environment:
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=password
      - POSTGRES_DB=medicinal_plants
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  redis:
    image: redis:7
    ports:
      - "6379:6379"

volumes:
  postgres_data:
```

### Build and Run
```bash
# Build Docker image
docker build -t medicinal-plant-app .

# Run container
docker run -p 5000:5000 medicinal-plant-app

# Using Docker Compose
docker-compose up -d
```

---

## 3. Cloud Deployment Options

### Option A: Heroku (Easiest)

**Procfile:**
```
web: gunicorn app_enhanced:app
```

**runtime.txt:**
```
python-3.10.12
```

**Deployment:**
```bash
# Install Heroku CLI
# Login
heroku login

# Create app
heroku create medicinal-plant-app

# Add PostgreSQL addon
heroku addons:create heroku-postgresql:hobby-dev

# Set environment variables
heroku config:set FLASK_ENV=production
heroku config:set SECRET_KEY=your-secret-key

# Deploy
git push heroku main
```

---

### Option B: AWS (Scalable)

#### Using AWS EC2

**1. Launch EC2 Instance**
```bash
# Ubuntu 22.04 LTS
# Instance type: t2.medium (for production)
# Storage: 50GB
```

**2. Connect and Setup**
```bash
# SSH into instance
ssh -i your-key.pem ubuntu@your-instance-ip

# Update system
sudo apt update && sudo apt upgrade -y

# Install dependencies
sudo apt install -y python3.10 python3-pip python3-venv \
    postgresql postgresql-contrib nginx

# Clone repository
git clone your-repo-url
cd medicinal-plant-app

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt

# Create .env file
nano .env
# Add:
# FLASK_ENV=production
# SECRET_KEY=your-secret-key
# DATABASE_URL=postgresql://...
```

**3. Configure Nginx**
```nginx
# /etc/nginx/sites-available/medicinal-plant-app
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static/ {
        alias /home/ubuntu/medicinal-plant-app/static/;
    }

    location /uploads/ {
        alias /home/ubuntu/medicinal-plant-app/static/uploads/;
    }
}
```

**4. Enable Nginx**
```bash
sudo ln -s /etc/nginx/sites-available/medicinal-plant-app \
    /etc/nginx/sites-enabled/

sudo nginx -t
sudo systemctl restart nginx
```

**5. Setup Systemd Service**
```ini
# /etc/systemd/system/medicinal-plant.service
[Unit]
Description=Medicinal Plant Application
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/medicinal-plant-app
Environment="PATH=/home/ubuntu/medicinal-plant-app/venv/bin"
ExecStart=/home/ubuntu/medicinal-plant-app/venv/bin/gunicorn \
    --workers 4 \
    --bind 127.0.0.1:5000 \
    app_enhanced:app

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable medicinal-plant
sudo systemctl start medicinal-plant
sudo systemctl status medicinal-plant
```

---

#### Using AWS RDS (Database)

```bash
# Create RDS PostgreSQL instance
aws rds create-db-instance \
    --db-instance-identifier medicinal-plants-db \
    --db-instance-class db.t3.micro \
    --engine postgres \
    --master-username admin \
    --master-user-password your-password \
    --allocated-storage 20

# Get endpoint
aws rds describe-db-instances \
    --db-instance-identifier medicinal-plants-db \
    --query 'DBInstances[0].Endpoint.Address'

# Update DATABASE_URL in .env
```

---

#### Using AWS S3 for Static Files

```python
# Install boto3
pip install boto3 flask-s3

# Configure S3
import boto3
from flask_s3 import FlaskS3

app.config['FLASKS3_BUCKET_NAME'] = 'medicinal-plant-assets'
FlaskS3(app)

# Upload static files
aws s3 cp static/ s3://medicinal-plant-assets/static/ --recursive
```

---

### Option C: Google Cloud Platform

**Using Cloud Run**
```bash
# Build and push to Container Registry
gcloud builds submit --tag gcr.io/PROJECT_ID/medicinal-plant-app

# Deploy to Cloud Run
gcloud run deploy medicinal-plant-app \
  --image gcr.io/PROJECT_ID/medicinal-plant-app \
  --platform managed \
  --region us-central1 \
  --memory 1Gi \
  --allow-unauthenticated

# Using Cloud SQL for database
gcloud sql instances create medicinal-plants-db \
  --database-version POSTGRES_15 \
  --tier db-f1-micro \
  --region us-central1
```

---

### Option D: DigitalOcean (Cost-Effective)

**1. Create Droplet**
```bash
# Ubuntu 22.04 x64
# Basic tier: $6/month
```

**2. Setup (Similar to AWS)**
```bash
# SSH into droplet
ssh root@your-droplet-ip

# Follow AWS EC2 setup steps above
```

**3. DigitalOcean App Platform**
```bash
# No need for manual setup
# Just push to GitHub, DigitalOcean deploys automatically
```

---

## 4. Database Migration

### SQLite to PostgreSQL

```python
# migrate_db.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app_enhanced import db, User, Plant, Identification, Favorite, Review

# Create engines
sqlite_engine = create_engine('sqlite:///medicinal_plants.db')
postgres_engine = create_engine('postgresql://user:password@localhost/medicinal_plants')

# Create tables in PostgreSQL
db.Model.metadata.create_all(postgres_engine)

# Copy data
Session = sessionmaker(bind=sqlite_engine)
session = Session()

for user in session.query(User).all():
    db.session.merge(user)

for plant in session.query(Plant).all():
    db.session.merge(plant)

# Continue for other tables...
db.session.commit()
```

---

## 5. Monitoring & Logging

### Sentry Integration (Error Tracking)
```python
import sentry_sdk
from sentry_sdk.integrations.flask import FlaskIntegration

sentry_sdk.init(
    dsn="your-sentry-dsn",
    integrations=[FlaskIntegration()],
    traces_sample_rate=1.0
)
```

### Logging Configuration
```python
import logging
from logging.handlers import RotatingFileHandler

if not app.debug:
    file_handler = RotatingFileHandler('logs/medicinal_plant.log')
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
    ))
    file_handler.setLevel(logging.INFO)
    app.logger.addHandler(file_handler)
```

---

## 6. Performance Optimization

### Caching with Redis
```python
from flask_caching import Cache

cache = Cache(app, config={'CACHE_TYPE': 'redis'})

@app.route('/api/plants')
@cache.cached(timeout=300)
def get_plants():
    return jsonify([plant.to_dict() for plant in Plant.query.all()])
```

### Database Query Optimization
```python
# Use eager loading
plants = Plant.query.options(
    joinedload(Plant.identifications),
    joinedload(Plant.reviews)
).all()

# Use pagination
plants = Plant.query.paginate(page=1, per_page=20)

# Use indexing
db.Index('idx_plant_name', Plant.name).create()
```

### CDN for Static Files
```html
<!-- Use CloudFlare for static assets -->
<link rel="stylesheet" href="https://cdn.your-domain.com/static/css/style.css">
<script src="https://cdn.your-domain.com/static/js/script.js"></script>
```

---

## 7. CI/CD Pipeline

### GitHub Actions Workflow
```yaml
# .github/workflows/deploy.yml
name: Deploy to Production

on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.10'
      
      - name: Install dependencies
        run: pip install -r requirements.txt
      
      - name: Run tests
        run: pytest

  deploy:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Deploy to production
        run: |
          # Deploy script here
```

---

## 8. Scaling Strategies

### Horizontal Scaling
```
Load Balancer
├── Web Server 1
├── Web Server 2
├── Web Server 3
└── Web Server 4

Database (PostgreSQL)
├── Read Replicas
└── Write Primary

Cache (Redis Cluster)
```

### Vertical Scaling
- Increase server resources (CPU, RAM)
- Upgrade database tier
- Increase cache capacity

---

## 9. Security Checklist

- [ ] Enable HTTPS/SSL
- [ ] Set secure cookies
- [ ] Implement CSRF protection
- [ ] Use environment variables for secrets
- [ ] Regular security audits
- [ ] Keep dependencies updated
- [ ] Enable database encryption
- [ ] Setup firewall rules
- [ ] Implement rate limiting
- [ ] Regular backups

---

## 10. Monitoring & Analytics

### Key Metrics to Monitor
- Response time
- Error rate
- Uptime percentage
- User engagement
- Database performance
- Server resource usage

### Tools
- New Relic
- DataDog
- Google Analytics
- Cloudflare Analytics
- Custom dashboards

---

## Estimated Costs

| Component | Local | Startup | Scale |
|-----------|-------|---------|-------|
| Server | Free | $50-100/mo | $500+/mo |
| Database | Free | $20-50/mo | $200+/mo |
| Storage | Free | $10-20/mo | $50+/mo |
| CDN | Free | $20-50/mo | $100+/mo |
| Monitoring | Free | $50/mo | $200+/mo |
| **Total** | **Free** | **$150-250** | **$1000+** |

---

## Summary

**Development:**
- Local Flask + SQLite
- Docker for consistency

**Staging:**
- Docker + PostgreSQL
- AWS/GCP/DigitalOcean

**Production:**
- Containerized deployment
- Managed database service
- CDN + Load balancing
- Monitoring & logging
- Auto-scaling enabled

**Target:** Handle 10,000+ concurrent users with <2s response time and 99.9% uptime.

