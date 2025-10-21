.PHONY: help build up down logs shell migrate createsuperuser test clean init load-models test-models

help:
	@echo "AI Model API - Available commands:"
	@echo "  make build         - Build Docker images"
	@echo "  make up            - Start all services"
	@echo "  make down          - Stop all services"
	@echo "  make logs          - View logs"
	@echo "  make shell         - Open Django shell"
	@echo "  make migrate       - Run database migrations"
	@echo "  make createsuperuser - Create Django superuser"
	@echo "  make test          - Run tests"
	@echo "  make clean         - Clean up containers and volumes"
	@echo "  make init          - Initialize with sample data + ML models"
	@echo "  make load-models   - Load pre-trained ML models"
	@echo "  make test-models   - Test ML models"

build:
	docker-compose build

up:
	docker-compose up -d
	@echo "Services started. API available at http://localhost:8000"
	@echo "Admin panel: http://localhost:8000/admin"
	@echo "API docs: http://localhost:8000/swagger"

down:
	docker-compose down

logs:
	docker-compose logs -f

shell:
	docker-compose exec web python manage.py shell

migrate:
	docker-compose exec web python manage.py migrate

makemigrations:
	docker-compose exec web python manage.py makemigrations

createsuperuser:
	docker-compose exec web python manage.py createsuperuser

test:
	docker-compose exec web python manage.py test

clean:
	docker-compose down -v
	docker system prune -f

init:
	docker-compose exec web python scripts/init_db.py
	docker-compose exec web python manage.py load_pretrained_models

load-models:
	docker-compose exec web python manage.py load_pretrained_models

test-models:
	docker-compose exec web python scripts/test_models.py

restart:
	docker-compose restart web

psql:
	docker-compose exec db psql -U aimodel_user -d aimodel_db

backup:
	docker-compose exec db pg_dump -U aimodel_user aimodel_db > backup_$$(date +%Y%m%d_%H%M%S).sql

collectstatic:
	docker-compose exec web python manage.py collectstatic --noinput

