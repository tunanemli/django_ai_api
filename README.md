# AI Model API

Production-ready Django REST API for serving machine learning models.

## Özellikler

- Django REST Framework ile RESTful API
- PostgreSQL database
- Redis caching
- Celery task queue
- JWT authentication
- Swagger/ReDoc documentation
- Docker containerization
- Nginx reverse proxy
- 4 hazır ML modeli (Hugging Face)

## Teknoloji Stack

**Backend:**
- Django 4.2
- Django REST Framework 3.14
- PostgreSQL 15
- Redis 7
- Celery

**ML/AI:**
- Transformers (Hugging Face)
- PyTorch
- Scikit-learn

**DevOps:**
- Docker & Docker Compose
- Nginx
- Gunicorn

## Hızlı Başlangıç

### 1. Environment Ayarları

`.env` dosyası oluşturun:

```env
DJANGO_SECRET_KEY=your-secret-key
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1

POSTGRES_DB=aimodel_db
POSTGRES_USER=aimodel_user
POSTGRES_PASSWORD=your-password
POSTGRES_HOST=db
POSTGRES_PORT=5432

REDIS_URL=redis://redis:6379/0
```

### 2. Docker ile Başlatma

```bash
docker-compose build
docker-compose up -d
```

### 3. Database Setup

```bash
docker-compose exec web python manage.py makemigrations
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py createsuperuser
```

### 4. ML Modellerini Yükle

```bash
docker-compose exec web python manage.py load_pretrained_models
```

### 5. API'yi Kullan

- Swagger UI: http://localhost:8000/swagger/
- Admin Panel: http://localhost:8000/admin/
- API Base: http://localhost:8000/api/v1/

## Hazır ML Modelleri

Proje 4 hazır model içerir:

1. **DistilBERT Sentiment Analysis** - Metin sentiment analizi (positive/negative)
2. **Twitter RoBERTa** - Sosyal medya sentiment analizi
3. **Emotion Detection** - 7 farklı duygu tespiti
4. **Zero-Shot Classifier** - Özel kategori sınıflandırma

## API Kullanımı

### Token Alma

```bash
curl -X POST http://localhost:8000/api/v1/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```

### Tahmin Yapma

```bash
curl -X POST http://localhost:8000/api/v1/predict/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "model_id": "model-uuid",
    "input_data": {"text": "This product is amazing!"}
  }'
```

## Proje Yapısı

```
.
├── api/                    # REST API endpoints
├── core/                   # Django settings
│   └── settings/
│       ├── base.py
│       ├── development.py
│       └── production.py
├── ml_models/              # ML model management
│   ├── models.py
│   ├── services.py
│   └── model_loader.py
├── nginx/                  # Nginx configuration
├── scripts/                # Utility scripts
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```

## API Endpoints

**Authentication:**
- `POST /api/v1/auth/token/` - JWT token alma
- `POST /api/v1/auth/token/refresh/` - Token yenileme

**Models:**
- `GET /api/v1/models/` - Model listesi
- `GET /api/v1/models/{id}/` - Model detayı
- `GET /api/v1/models/{id}/statistics/` - Model istatistikleri

**Predictions:**
- `POST /api/v1/predict/` - Tahmin yapma
- `POST /api/v1/predict/batch/` - Toplu tahmin
- `GET /api/v1/predictions/` - Tahmin geçmişi

**Feedback:**
- `POST /api/v1/feedback/` - Model feedback
- `GET /api/v1/feedback/` - Feedback listesi

## Development

### Local Development

```bash
# Virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Dependencies
pip install -r requirements.txt

# Database
python manage.py migrate

# Run server
python manage.py runserver
```

### Test

```bash
docker-compose exec web python manage.py test
```

### Code Quality

```bash
pip install -r requirements-dev.txt
black .
flake8 .
```

## Production Deployment

Production için:

1. `DJANGO_DEBUG=False` ayarlayın
2. Güçlü `SECRET_KEY` kullanın
3. `ALLOWED_HOSTS` yapılandırın
4. HTTPS aktifleştirin
5. Database backup stratejisi oluşturun
6. Monitoring ekleyin

Detaylı bilgi için `docs/PROJECT_DOCUMENTATION.md` dosyasına bakın.

## Güvenlik

- JWT token authentication
- CORS yapılandırması
- Rate limiting
- SQL injection koruması
- XSS koruması
- HTTPS ready

## Performance

- Redis caching
- Database connection pooling
- Query optimization
- Static file caching
- Gunicorn multi-worker

## Monitoring

- Health check endpoint
- Structured logging
- Error tracking (Sentry entegrasyonu)
- Metrics collection

## Dokümantasyon

- **README.md** - Bu dosya
- **NASIL_CALISTIRILIR.md** - Detaylı kurulum ve kullanım
- **docs/PROJECT_DOCUMENTATION.md** - Teknik dokümantasyon

