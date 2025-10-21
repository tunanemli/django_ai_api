# AI Model API - Proje Dökümantasyonu

## İçindekiler
1. [Proje Hakkında](#proje-hakkında)
2. [Mimari Tasarım](#mimari-tasarım)
3. [Kurulum ve Yapılandırma](#kurulum-ve-yapılandırma)
4. [API Referansı](#api-referansı)
5. [Database Şeması](#database-şeması)
6. [Güvenlik](#güvenlik)
7. [Deployment](#deployment)
8. [Sorun Giderme](#sorun-giderme)

---

## Proje Hakkında

### Genel Bakış
Bu proje, machine learning modellerini REST API üzerinden sunmak için geliştirilmiş, production-ready bir Django uygulamasıdır. Hugging Face'den hazır modeller kullanarak NLP görevleri (sentiment analysis, emotion detection, text classification) gerçekleştirebilirsiniz.

### Temel Özellikler
- ✅ RESTful API tasarımı
- ✅ JWT tabanlı authentication
- ✅ PostgreSQL database
- ✅ Redis caching
- ✅ Celery task queue
- ✅ Docker containerization
- ✅ Nginx reverse proxy
- ✅ Swagger/ReDoc documentation
- ✅ Rate limiting
- ✅ Comprehensive logging

### Teknoloji Stack

**Backend Framework:**
```
Django 4.2.7
Django REST Framework 3.14.0
```

**Database:**
```
PostgreSQL 15 (Production)
SQLite (Development - optional)
```

**Cache & Message Broker:**
```
Redis 7
```

**Web Server:**
```
Gunicorn (WSGI server)
Nginx (Reverse proxy)
```

**ML Libraries:**
```
transformers 4.35.2
torch 2.1.0
scikit-learn 1.3.2
```

**DevOps:**
```
Docker & Docker Compose
```

---

## Mimari Tasarım

### Katmanlı Mimari

```
┌─────────────────────────────────────────────┐
│           PRESENTATION LAYER                │
│  (Nginx → Load Balancing & Static Files)    │
└────────────────┬────────────────────────────┘
                 │
┌────────────────▼────────────────────────────┐
│          APPLICATION LAYER                  │
│  ┌──────────────┐      ┌──────────────┐    │
│  │   Gunicorn   │      │    Celery    │    │
│  │  (4 workers) │      │   Workers    │    │
│  └──────┬───────┘      └──────┬───────┘    │
│         │                     │             │
│  ┌──────▼─────────────────────▼───────┐    │
│  │      Django Application            │    │
│  │  ┌─────────┐  ┌──────────────┐    │    │
│  │  │   API   │  │  ML Services │    │    │
│  │  │ Views   │  │   (Business  │    │    │
│  │  │         │  │    Logic)    │    │    │
│  │  └────┬────┘  └──────┬───────┘    │    │
│  │       │              │             │    │
│  │  ┌────▼──────────────▼───────┐    │    │
│  │  │   ORM (Django Models)     │    │    │
│  │  └────────────────────────────┘    │    │
│  └────────────────────────────────────┘    │
└────────────────┬────────────────────────────┘
                 │
┌────────────────▼────────────────────────────┐
│            DATA LAYER                       │
│  ┌──────────────┐      ┌──────────────┐    │
│  │  PostgreSQL  │      │    Redis     │    │
│  │   Database   │      │    Cache     │    │
│  └──────────────┘      └──────────────┘    │
└─────────────────────────────────────────────┘
```

### Servis Katmanı Tasarımı

API endpoint'leri doğrudan business logic içermez. Bunun yerine:

1. **Views** - HTTP request/response handling
2. **Serializers** - Data validation & transformation
3. **Services** - Business logic & ML operations
4. **Models** - Data persistence

**Örnek Flow:**
```python
Request → View → Serializer (validate) → Service (process) → Model (save) → Response
```

### Database Tasarımı

**Ana Tablolar:**

**MLModel**
- Model bilgilerini saklar
- Metadata (input/output shape, metrics)
- Version control
- Usage statistics

**Prediction**
- Her tahmin request'ini kaydeder
- Input/output data
- Performance metrics
- User tracking

**ModelFeedback**
- Kullanıcı feedback'leri
- Model accuracy tracking
- Continuous improvement için veri

**İlişkiler:**
```
User ──┬─→ MLModel (1:N)
       └─→ Prediction (1:N) ──→ ModelFeedback (1:1)
                ↑
MLModel ────────┘ (1:N)
```

---

## Kurulum ve Yapılandırma

### Gereksinimler

**Sistem:**
- Docker Desktop 20.10+
- Docker Compose 2.0+
- 4GB+ RAM
- 10GB+ Disk space

**Opsiyonel:**
- NVIDIA GPU (model inference için)
- Python 3.11+ (local development için)

### Adım Adım Kurulum

#### 1. Repository Clone

```bash
git clone <repository-url>
cd d
```

#### 2. Environment Yapılandırması

```bash
# .env dosyası oluştur
cp .env.example .env

# Düzenle
nano .env  # veya başka bir editor
```

**Kritik Değişkenler:**
```env
# MUTLAKA değiştirin!
DJANGO_SECRET_KEY=<50+ karakter random string>
POSTGRES_PASSWORD=<güçlü bir şifre>

# Production için
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# CORS (frontend domain)
CORS_ALLOWED_ORIGINS=https://yourdomain.com
```

**Secret Key Oluşturma:**
```python
import secrets
print(secrets.token_urlsafe(50))
```

#### 3. Docker Build

```bash
# Development
docker-compose build

# Production (multi-stage build)
docker-compose -f docker-compose.prod.yml build
```

#### 4. İlk Başlatma

```bash
# Servisleri başlat
docker-compose up -d

# Database migration
docker-compose exec web python manage.py migrate

# Static files
docker-compose exec web python manage.py collectstatic --noinput

# Superuser oluştur
docker-compose exec web python manage.py createsuperuser

# ML modelleri yükle
docker-compose exec web python manage.py load_pretrained_models
```

#### 5. Health Check

```bash
# API health
curl http://localhost:8000/api/v1/health/

# Database connection
docker-compose exec web python manage.py dbshell

# Redis connection
docker-compose exec redis redis-cli ping
```

### Yapılandırma Dosyaları

#### Settings Structure

```python
core/settings/
├── __init__.py
├── base.py          # Ortak ayarlar
├── development.py   # Local development
└── production.py    # Production deployment
```

**Ortam Seçimi:**
```bash
# Development
export DJANGO_SETTINGS_MODULE=core.settings.development

# Production
export DJANGO_SETTINGS_MODULE=core.settings.production
```

#### Nginx Yapılandırması

**nginx/nginx.conf:**
- Rate limiting: 10 req/s per IP
- Static file caching: 30 days
- Media file caching: 7 days
- Gzip compression
- Security headers

**Özelleştirme:**
```nginx
# Rate limit değiştirme
limit_req_zone $binary_remote_addr zone=api_limit:10m rate=20r/s;

# Upload size artırma
client_max_body_size 50M;
```

#### Gunicorn Yapılandırması

**Optimal worker sayısı:**
```
workers = (2 × CPU_CORES) + 1
```

**Özelleştirme:**
```bash
# docker-compose.yml
command: gunicorn --workers 8 --threads 4 --timeout 120 ...
```

---

## API Referansı

### Authentication

#### Token Alma
```http
POST /api/v1/auth/token/
Content-Type: application/json

{
  "username": "your_username",
  "password": "your_password"
}
```

**Response:**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLC...",
  "refresh": "eyJ0eXAiOiJKV1QiLC..."
}
```

**Token Lifetime:**
- Access token: 60 minutes
- Refresh token: 24 hours

#### Token Kullanımı
```http
GET /api/v1/models/
Authorization: Bearer <access_token>
```

#### Token Yenileme
```http
POST /api/v1/auth/token/refresh/
Content-Type: application/json

{
  "refresh": "eyJ0eXAiOiJKV1QiLC..."
}
```

### ML Models Endpoint

#### List Models
```http
GET /api/v1/models/
Authorization: Bearer <token>

# Query parameters
?status=active
?model_type=nlp
?search=sentiment
?ordering=-created_at
?page=1
```

**Response:**
```json
{
  "count": 10,
  "next": "http://api/v1/models/?page=2",
  "previous": null,
  "results": [
    {
      "id": "uuid",
      "name": "DistilBERT Sentiment",
      "model_type": "nlp",
      "version": "1.0.0",
      "status": "active",
      "total_predictions": 1523,
      "created_at": "2024-01-01T10:00:00Z"
    }
  ]
}
```

#### Get Model Details
```http
GET /api/v1/models/{model_id}/
Authorization: Bearer <token>
```

**Response:**
```json
{
  "id": "uuid",
  "name": "DistilBERT Sentiment Analysis",
  "description": "Fast sentiment analysis...",
  "model_type": "nlp",
  "version": "1.0.0",
  "status": "active",
  "input_shape": {
    "text": "string",
    "max_length": 512
  },
  "output_shape": {
    "sentiment": "string",
    "confidence": "float"
  },
  "metrics": {
    "accuracy": 0.912,
    "f1_score": 0.908
  },
  "hyperparameters": {
    "model_name": "distilbert-base-uncased-finetuned-sst-2-english"
  },
  "total_predictions": 1523,
  "last_used_at": "2024-01-15T14:30:00Z",
  "created_by": {
    "id": 1,
    "username": "admin"
  },
  "created_at": "2024-01-01T10:00:00Z",
  "updated_at": "2024-01-15T12:00:00Z"
}
```

#### Model Statistics
```http
GET /api/v1/models/{model_id}/statistics/
Authorization: Bearer <token>
```

**Response:**
```json
{
  "model_name": "DistilBERT Sentiment",
  "model_version": "1.0.0",
  "total_predictions": 1523,
  "completed_predictions": 1500,
  "failed_predictions": 23,
  "success_rate": 98.49,
  "avg_processing_time": 0.156,
  "avg_confidence": 0.893
}
```

### Predictions Endpoint

#### Make Prediction
```http
POST /api/v1/predict/
Authorization: Bearer <token>
Content-Type: application/json

{
  "model_id": "model-uuid",
  "input_data": {
    "text": "This product is amazing!"
  }
}
```

**Response (Success):**
```json
{
  "id": "prediction-uuid",
  "model": {
    "id": "model-uuid",
    "name": "DistilBERT Sentiment",
    "model_type": "nlp"
  },
  "user": {
    "id": 1,
    "username": "user123"
  },
  "status": "completed",
  "input_data": {
    "text": "This product is amazing!"
  },
  "output_data": {
    "sentiment": "positive",
    "confidence": 0.9987,
    "label": "POSITIVE",
    "analysis": "Classification: POSITIVE with 99.87% confidence"
  },
  "confidence_score": 0.9987,
  "processing_time": 0.156,
  "created_at": "2024-01-15T14:30:00Z",
  "completed_at": "2024-01-15T14:30:00Z",
  "client_ip": "192.168.1.100",
  "user_agent": "Mozilla/5.0..."
}
```

**Response (Error):**
```json
{
  "id": "prediction-uuid",
  "status": "failed",
  "error_message": "Model not found",
  "processing_time": 0.023
}
```

#### Batch Predictions
```http
POST /api/v1/predict/batch/
Authorization: Bearer <token>
Content-Type: application/json

{
  "model_id": "model-uuid",
  "batch_data": [
    {"text": "Great product!"},
    {"text": "Terrible experience."},
    {"text": "It's okay."}
  ]
}
```

**Limits:**
- Max batch size: 100 items
- Timeout: 60 seconds per batch

#### List User Predictions
```http
GET /api/v1/predictions/
Authorization: Bearer <token>

# Query parameters
?status=completed
?model=model-uuid
?ordering=-created_at
```

### Feedback Endpoint

#### Submit Feedback
```http
POST /api/v1/feedback/
Authorization: Bearer <token>
Content-Type: application/json

{
  "prediction": "prediction-uuid",
  "rating": 5,
  "comment": "Very accurate prediction!",
  "is_correct": true,
  "correct_output": null
}
```

**Rating Scale:** 1-5
- 1: Very Poor
- 2: Poor
- 3: Average
- 4: Good
- 5: Excellent

### Error Responses

**401 Unauthorized:**
```json
{
  "detail": "Authentication credentials were not provided."
}
```

**400 Bad Request:**
```json
{
  "model_id": ["This field is required."],
  "input_data": ["This field is required."]
}
```

**429 Too Many Requests:**
```json
{
  "detail": "Request was throttled. Expected available in 60 seconds."
}
```

**500 Internal Server Error:**
```json
{
  "error": "Prediction failed",
  "detail": "Model loading error"
}
```

---

## Database Şeması

### Tablolar ve İlişkiler

#### auth_user (Django Default)
```sql
CREATE TABLE auth_user (
    id SERIAL PRIMARY KEY,
    username VARCHAR(150) UNIQUE NOT NULL,
    email VARCHAR(254),
    password VARCHAR(128) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    is_staff BOOLEAN DEFAULT FALSE,
    is_superuser BOOLEAN DEFAULT FALSE,
    date_joined TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

#### ml_models_mlmodel
```sql
CREATE TABLE ml_models_mlmodel (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) UNIQUE NOT NULL,
    description TEXT,
    model_type VARCHAR(50) NOT NULL,
    version VARCHAR(50) DEFAULT '1.0.0',
    status VARCHAR(20) DEFAULT 'active',
    model_file VARCHAR(100),
    input_shape JSONB DEFAULT '{}',
    output_shape JSONB DEFAULT '{}',
    metrics JSONB DEFAULT '{}',
    hyperparameters JSONB DEFAULT '{}',
    total_predictions BIGINT DEFAULT 0,
    last_used_at TIMESTAMP WITH TIME ZONE,
    created_by_id INTEGER REFERENCES auth_user(id) ON DELETE SET NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_mlmodel_status_type ON ml_models_mlmodel(status, model_type);
CREATE INDEX idx_mlmodel_created ON ml_models_mlmodel(created_at DESC);
```

#### ml_models_prediction
```sql
CREATE TABLE ml_models_prediction (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    model_id UUID REFERENCES ml_models_mlmodel(id) ON DELETE CASCADE,
    user_id INTEGER REFERENCES auth_user(id) ON DELETE SET NULL,
    input_data JSONB NOT NULL,
    output_data JSONB,
    confidence_score REAL,
    status VARCHAR(20) DEFAULT 'pending',
    error_message TEXT,
    processing_time REAL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    completed_at TIMESTAMP WITH TIME ZONE,
    client_ip INET,
    user_agent VARCHAR(255)
);

CREATE INDEX idx_prediction_model_status ON ml_models_prediction(model_id, status);
CREATE INDEX idx_prediction_user_created ON ml_models_prediction(user_id, created_at DESC);
CREATE INDEX idx_prediction_created ON ml_models_prediction(created_at DESC);
```

#### ml_models_modelfeedback
```sql
CREATE TABLE ml_models_modelfeedback (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    prediction_id UUID UNIQUE REFERENCES ml_models_prediction(id) ON DELETE CASCADE,
    user_id INTEGER REFERENCES auth_user(id) ON DELETE SET NULL,
    rating INTEGER CHECK (rating >= 1 AND rating <= 5),
    comment TEXT,
    is_correct BOOLEAN,
    correct_output JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_feedback_created ON ml_models_modelfeedback(created_at DESC);
```

### Database Maintenance

#### Backup
```bash
# Docker üzerinden
docker-compose exec db pg_dump -U aimodel_user aimodel_db > backup.sql

# Gzip ile compress
docker-compose exec db pg_dump -U aimodel_user aimodel_db | gzip > backup.sql.gz
```

#### Restore
```bash
# SQL dosyasından
docker-compose exec -T db psql -U aimodel_user aimodel_db < backup.sql

# Gzip dosyasından
gunzip < backup.sql.gz | docker-compose exec -T db psql -U aimodel_user aimodel_db
```

#### Vacuum & Analyze
```bash
docker-compose exec db psql -U aimodel_user aimodel_db -c "VACUUM ANALYZE;"
```

---

## Güvenlik

### Authentication & Authorization

**JWT Token:**
- HS256 algorithm
- 60 dakika lifetime (access)
- 24 saat lifetime (refresh)
- Stateless authentication

**Permission Levels:**
- Anonymous: Health check only
- Authenticated: API access
- Staff: Admin panel + full API
- Superuser: All permissions

### Rate Limiting

**DRF Level:**
```python
'anon': '100/day'      # Anonymous users
'user': '1000/day'     # Authenticated users
```

**Nginx Level:**
```nginx
limit_req_zone $binary_remote_addr zone=api_limit:10m rate=10r/s;
limit_req zone=api_limit burst=20 nodelay;
```

### CORS Configuration

**Development:**
```python
CORS_ALLOW_ALL_ORIGINS = True  # Only for dev!
```

**Production:**
```python
CORS_ALLOWED_ORIGINS = [
    'https://yourdomain.com',
    'https://www.yourdomain.com',
]
CORS_ALLOW_CREDENTIALS = True
```

### Security Headers

**Nginx tarafından eklenen:**
```nginx
X-Frame-Options: SAMEORIGIN
X-Content-Type-Options: nosniff
X-XSS-Protection: 1; mode=block
Referrer-Policy: no-referrer-when-downgrade
```

**Production Django settings:**
```python
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000
```

### Input Validation

**Serializer Level:**
- Automatic type checking
- Length validation
- Custom validators
- Required field validation

**Service Level:**
- Business logic validation
- Model state verification
- Permission checks

### SQL Injection Protection

Django ORM otomatik olarak:
- Parameterized queries
- Query escaping
- Safe type coercion

**Güvensiz (kullanmayın):**
```python
Model.objects.raw(f"SELECT * FROM table WHERE id={user_input}")
```

**Güvenli:**
```python
Model.objects.filter(id=user_input)
```

---

## Deployment

### Production Checklist

- [ ] `DEBUG = False`
- [ ] Strong `SECRET_KEY` (50+ characters)
- [ ] Proper `ALLOWED_HOSTS`
- [ ] HTTPS enabled
- [ ] Database backups configured
- [ ] Error monitoring (Sentry)
- [ ] Log aggregation
- [ ] Rate limiting configured
- [ ] CORS properly set
- [ ] Static files served correctly
- [ ] Database connection pooling
- [ ] Celery workers running
- [ ] Health checks working

### Docker Compose Production

```yaml
# docker-compose.prod.yml
version: '3.8'

services:
  web:
    build:
      context: .
      dockerfile: Dockerfile.prod
    environment:
      - DJANGO_SETTINGS_MODULE=core.settings.production
    deploy:
      replicas: 3
      resources:
        limits:
          cpus: '2'
          memory: 2G
```

### Kubernetes Deployment (Örnek)

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: aimodel-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: aimodel-api
  template:
    metadata:
      labels:
        app: aimodel-api
    spec:
      containers:
      - name: web
        image: aimodel-api:latest
        ports:
        - containerPort: 8000
        env:
        - name: DJANGO_SETTINGS_MODULE
          value: "core.settings.production"
        resources:
          requests:
            memory: "1Gi"
            cpu: "500m"
          limits:
            memory: "2Gi"
            cpu: "1000m"
```

### Monitoring

**Health Check Endpoint:**
```bash
# Kubernetes liveness probe
livenessProbe:
  httpGet:
    path: /api/v1/health/
    port: 8000
  initialDelaySeconds: 30
  periodSeconds: 10
```

**Prometheus Metrics (Opsiyonel):**
```python
# Install: django-prometheus
INSTALLED_APPS += ['django_prometheus']

# Metrics endpoint: /metrics
```

### Logging

**Log Levels:**
- DEBUG: Development only
- INFO: General information
- WARNING: Warning messages
- ERROR: Error events
- CRITICAL: Critical issues

**Log Locations:**
```
/app/logs/django.log      # Application logs
/var/log/nginx/access.log # Nginx access
/var/log/nginx/error.log  # Nginx errors
```

**Centralized Logging (Tavsiye):**
- ELK Stack (Elasticsearch, Logstash, Kibana)
- Grafana Loki
- CloudWatch (AWS)

---

## Sorun Giderme

### Yaygın Hatalar

#### 1. "Port already in use"
```bash
# Port kullanımını kontrol et
netstat -tulpn | grep :8000

# Container'ı durdur
docker-compose down

# Farklı port kullan (docker-compose.yml)
ports:
  - "8001:8000"
```

#### 2. "Database connection refused"
```bash
# Database container'ı kontrol et
docker-compose ps db

# Logları incele
docker-compose logs db

# Database'i restart et
docker-compose restart db
```

#### 3. "Model not found"
```bash
# Modelleri yükle
docker-compose exec web python manage.py load_pretrained_models

# Model listesini kontrol et
docker-compose exec web python manage.py shell
>>> from ml_models.models import MLModel
>>> MLModel.objects.all()
```

#### 4. "Out of memory"
```bash
# Docker memory limitini artır
# docker-compose.yml
deploy:
  resources:
    limits:
      memory: 4G
```

#### 5. "Slow predictions"
```bash
# İlk tahmin yavaştır (model loading)
# Sonraki tahminler cache'den hızlı olur

# Cache'i kontrol et
docker-compose exec redis redis-cli
> KEYS *
```

### Debug Mode

```bash
# Django shell
docker-compose exec web python manage.py shell

# Database shell
docker-compose exec web python manage.py dbshell

# Redis CLI
docker-compose exec redis redis-cli

# Container içine gir
docker-compose exec web bash
```

### Performance Tuning

**Database:**
```python
# Connection pooling
DATABASES['default']['CONN_MAX_AGE'] = 600
```

**Caching:**
```python
# Cache queries
from django.core.cache import cache
result = cache.get('key')
if not result:
    result = expensive_operation()
    cache.set('key', result, 3600)
```

**Gunicorn Workers:**
```bash
# Optimal: (2 × CPU) + 1
workers = 9  # for 4-core CPU
```

---

## Appendix

### Useful Commands

```bash
# Container management
docker-compose up -d           # Start
docker-compose down            # Stop
docker-compose restart web     # Restart service
docker-compose logs -f web     # View logs

# Django management
python manage.py migrate       # Run migrations
python manage.py makemigrations # Create migrations
python manage.py createsuperuser # Create admin
python manage.py collectstatic # Collect static files
python manage.py shell         # Django shell

# Database
python manage.py dbshell       # Database CLI
python manage.py dumpdata > backup.json # Export data
python manage.py loaddata backup.json   # Import data

# Testing
python manage.py test          # Run tests
pytest                         # With pytest
coverage run -m pytest         # With coverage

# Celery
celery -A core worker -l info  # Start worker
celery -A core beat -l info    # Start beat
celery -A core inspect active  # Check tasks
```

### Environment Variables Reference

```env
# Django
DJANGO_SECRET_KEY=<secret>
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=domain1.com,domain2.com
DJANGO_SETTINGS_MODULE=core.settings.production

# Database
POSTGRES_DB=aimodel_db
POSTGRES_USER=aimodel_user
POSTGRES_PASSWORD=<password>
POSTGRES_HOST=db
POSTGRES_PORT=5432

# Redis
REDIS_URL=redis://redis:6379/0

# ML Models
MODEL_PATH=/app/ml_models/saved_models/
MAX_PREDICTION_SIZE=10485760

# CORS
CORS_ALLOWED_ORIGINS=https://domain.com

# Email (optional)
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=<email>
EMAIL_HOST_PASSWORD=<password>

# Sentry (optional)
SENTRY_DSN=<sentry-dsn>
```

### API Response Codes

- **200 OK** - Success
- **201 Created** - Resource created
- **400 Bad Request** - Invalid input
- **401 Unauthorized** - Authentication required
- **403 Forbidden** - Permission denied
- **404 Not Found** - Resource not found
- **429 Too Many Requests** - Rate limit exceeded
- **500 Internal Server Error** - Server error

---

**Son Güncelleme:** 2024-01-15  
**Versiyon:** 1.0.0  
**Yazarlar:** Development Team

