import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.development')
django.setup()

from django.contrib.auth.models import User
from ml_models.models import MLModel


def create_sample_data():
    
    if not User.objects.filter(username='admin').exists():
        admin = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='admin123'
        )
        print(f"✓ Created admin user: admin/admin123")
    else:
        admin = User.objects.get(username='admin')
        print(f"✓ Admin user already exists")
    
    models_data = [
        {
            'name': 'Sentiment Analysis Model',
            'description': 'BERT-based sentiment analysis model for text classification',
            'model_type': 'nlp',
            'version': '1.0.0',
            'status': 'active',
            'input_shape': {'text': 'string', 'max_length': 512},
            'output_shape': {'sentiment': 'string', 'confidence': 'float'},
            'metrics': {'accuracy': 0.92, 'f1_score': 0.91},
            'hyperparameters': {'model_name': 'bert-base-uncased', 'learning_rate': 0.001}
        },
        {
            'name': 'Image Classification Model',
            'description': 'ResNet50 model for image classification',
            'model_type': 'computer_vision',
            'version': '2.1.0',
            'status': 'active',
            'input_shape': {'image': 'array', 'shape': [224, 224, 3]},
            'output_shape': {'class': 'string', 'confidence': 'float', 'top_5': 'array'},
            'metrics': {'accuracy': 0.89, 'top_5_accuracy': 0.96},
            'hyperparameters': {'model': 'resnet50', 'pretrained': True}
        },
        {
            'name': 'Price Prediction Model',
            'description': 'Regression model for predicting house prices',
            'model_type': 'regression',
            'version': '1.2.0',
            'status': 'active',
            'input_shape': {'features': ['bedrooms', 'bathrooms', 'sqft', 'location']},
            'output_shape': {'price': 'float', 'confidence_interval': 'array'},
            'metrics': {'rmse': 15000, 'r2_score': 0.85},
            'hyperparameters': {'algorithm': 'random_forest', 'n_estimators': 100}
        },
        {
            'name': 'Customer Segmentation Model',
            'description': 'K-means clustering for customer segmentation',
            'model_type': 'clustering',
            'version': '1.0.0',
            'status': 'inactive',
            'input_shape': {'features': ['age', 'income', 'spending_score']},
            'output_shape': {'cluster': 'int', 'cluster_name': 'string'},
            'metrics': {'silhouette_score': 0.75, 'inertia': 1250},
            'hyperparameters': {'n_clusters': 5, 'algorithm': 'kmeans'}
        }
    ]
    
    created_count = 0
    for model_data in models_data:
        if not MLModel.objects.filter(name=model_data['name']).exists():
            MLModel.objects.create(created_by=admin, **model_data)
            print(f"✓ Created model: {model_data['name']}")
            created_count += 1
        else:
            print(f"○ Model already exists: {model_data['name']}")
    
    print(f"\n{'='*60}")
    print(f"Database initialization complete!")
    print(f"Created {created_count} new models")
    print(f"Total models in database: {MLModel.objects.count()}")
    print(f"{'='*60}")


if __name__ == '__main__':
    print("Initializing database with sample data...\n")
    create_sample_data()
