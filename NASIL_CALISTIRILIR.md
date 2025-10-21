# Projeyi Çalıştırma Rehberi

## Gereksinimler

- Docker Desktop
- 4GB+ RAM
- 10GB+ disk alanı

## Kurulum Adımları

### 1. Environment Dosyası

Proje klasöründe `.env` dosyası oluşturun:

```env
DJANGO_SECRET_KEY=django-super-secret-key-production-change-this-12345678
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0
DJANGO_SETTINGS_MODULE=core.settings.development

POSTGRES_DB=aimodel_db
POSTGRES_USER=aimodel_user
POSTGRES_PASSWORD=123456789
POSTGRES_HOST=db
POSTGRES_PORT=5432

REDIS_URL=redis://redis:6379/0

MODEL_PATH=/app/ml_models/saved_models/
MAX_PREDICTION_SIZE=10485760

CORS_ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000
```

### 2. Docker Başlatma

```powershell
# İmajları oluştur
docker-compose build

# Servisleri başlat
docker-compose up -d
```

### 3. Database Kurulumu

```powershell
# Migration dosyalarını oluştur
docker-compose exec web python manage.py makemigrations

# Migration'ları uygula
docker-compose exec web python manage.py migrate

# Admin kullanıcısı oluştur
docker-compose exec web python manage.py createsuperuser
```

Admin bilgileri:
- Username: admin
- Email: admin@example.com
- Password: admin123

### 4. ML Modellerini Yükle

```powershell
docker-compose exec web python manage.py load_pretrained_models
```

### 5. Test Örneklerini Yükle

```powershell
docker-compose exec web python scripts/load_test_examples.py
```

## API Kullanımı

### Swagger UI

Tarayıcıda açın:
```
http://localhost:8000/swagger/
```

### Token Alma

PowerShell:
```powershell
$response = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/auth/token/" -Method POST -Body (@{username="admin";password="admin123"} | ConvertTo-Json) -ContentType "application/json"
$token = $response.access
```

### API Çağrısı

```powershell
$headers = @{
    "Authorization" = "Bearer $token"
    "Content-Type" = "application/json"
}

$models = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/models/" -Headers $headers
```

### Tahmin Yapma

```powershell
$modelId = $models.results[0].id
$predictionData = @{
    model_id = $modelId
    input_data = @{text = "This product is amazing!"}
} | ConvertTo-Json -Depth 3

$prediction = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/predict/" -Method POST -Headers $headers -Body $predictionData -ContentType "application/json"
```

## Swagger'da Authentication

1. POST /api/v1/auth/token/ endpoint'ine gidin
2. Try it out butonuna tıklayın
3. Request body:
```json
{
  "username": "admin",
  "password": "admin123"
}
```
4. Execute ile token'ı alın
5. Token'ı kopyalayın
6. Swagger'daki herhangi bir endpoint'te Parameters kısmına:
   - Header name: Authorization
   - Value: Bearer TOKEN_BURAYA

## Yararlı Komutlar

### Container Yönetimi

```powershell
# Container'ları listele
docker-compose ps

# Logları görüntüle
docker-compose logs -f web

# Servisleri durdur
docker-compose down

# Yeniden başlat
docker-compose restart web
```

### Django Komutları

```powershell
# Django shell
docker-compose exec web python manage.py shell

# Migration oluştur
docker-compose exec web python manage.py makemigrations

# Migration uygula
docker-compose exec web python manage.py migrate

# Static files
docker-compose exec web python manage.py collectstatic
```

### Database İşlemleri

```powershell
# PostgreSQL shell
docker-compose exec db psql -U aimodel_user -d aimodel_db

# Database backup
docker-compose exec db pg_dump -U aimodel_user aimodel_db > backup.sql
```

## Sorun Giderme

### Port Kullanımda

```powershell
netstat -ano | findstr :8000
```

Port kullanılıyorsa docker-compose.yml'de portu değiştirin.

### Web Container Yeniden Başlamıyor

```powershell
# Logları kontrol et
docker-compose logs web --tail=50

# Yeniden build et
docker-compose down
docker-compose build web
docker-compose up -d
```

### Migration Hatası

```powershell
# Tüm migration'ları sıfırla
docker-compose exec web python manage.py migrate --run-syncdb
```

### Model Yükleme Hatası

İlk tahmin yavaş olabilir çünkü model Hugging Face'den indiriliyor (yaklaşık 500MB). Sonraki tahminler cache'den hızlı gelecektir.

## Endpoint'ler

### Ana URL'ler

- API Base: http://localhost:8000/api/v1/
- Swagger: http://localhost:8000/swagger/
- ReDoc: http://localhost:8000/redoc/
- Admin: http://localhost:8000/admin/

### API Endpoint'leri

**Authentication:**
- POST /api/v1/auth/token/ - Token al
- POST /api/v1/auth/token/refresh/ - Token yenile
- POST /api/v1/auth/token/verify/ - Token doğrula

**Models:**
- GET /api/v1/models/ - Modelleri listele
- GET /api/v1/models/{id}/ - Model detayı
- GET /api/v1/models/{id}/statistics/ - Model istatistikleri

**Predictions:**
- POST /api/v1/predict/ - Tahmin yap
- POST /api/v1/predict/batch/ - Toplu tahmin
- GET /api/v1/predictions/ - Tahminleri listele
- GET /api/v1/predictions/{id}/ - Tahmin detayı

**Feedback:**
- POST /api/v1/feedback/ - Feedback gönder
- GET /api/v1/feedback/ - Feedback listele

**Health:**
- GET /api/v1/health/ - Sistem durumu

## Production Deployment

Production ortamı için:

1. `.env` dosyasında:
   - DJANGO_DEBUG=False
   - DJANGO_SECRET_KEY değiştir
   - DJANGO_ALLOWED_HOSTS ayarla
   - Güçlü şifreler kullan

2. HTTPS konfigürasyonu için nginx/nginx.conf düzenle

3. Database backup stratejisi belirle

4. Log toplama sistemi kur

5. Monitoring ekle (Sentry vb.)

## Test

```powershell
# Unit testleri çalıştır
docker-compose exec web python manage.py test

# Specific app test
docker-compose exec web python manage.py test ml_models

# Coverage ile
docker-compose exec web coverage run --source='.' manage.py test
docker-compose exec web coverage report
```
