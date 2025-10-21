from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from ml_models.models import MLModel
from ml_models.model_loader import PretrainedModels
import uuid


class Command(BaseCommand):
    help = 'Load pre-trained Hugging Face models into the database'

    def add_arguments(self, parser):
        parser.add_argument(
            '--admin-username',
            type=str,
            default='admin',
            help='Username of the admin user to assign models to'
        )

    def handle(self, *args, **options):
        admin_username = options['admin_username']
        
        try:
            admin_user = User.objects.get(username=admin_username)
        except User.DoesNotExist:
            self.stdout.write(
                self.style.ERROR(f'Admin user "{admin_username}" not found.')
            )
            self.stdout.write('Please create an admin user first with: python manage.py createsuperuser')
            return
        
        self.stdout.write(self.style.SUCCESS('\n🤖 Loading Pre-trained Models...\n'))
        
        models_to_create = []
        
        models_to_create.append({
            'name': 'DistilBERT Sentiment Analysis',
            'description': 'Fast and accurate sentiment analysis using DistilBERT fine-tuned on SST-2 dataset. Classifies text as positive or negative.',
            'model_type': 'nlp',
            'version': '1.0.0',
            'status': 'active',
            'input_shape': {
                'text': 'string',
                'max_length': 512,
                'example': 'This product is amazing!'
            },
            'output_shape': {
                'sentiment': 'string (positive/negative)',
                'confidence': 'float (0-1)',
                'label': 'string',
                'analysis': 'string'
            },
            'metrics': {
                'accuracy': 0.912,
                'f1_score': 0.908,
                'dataset': 'SST-2',
                'parameters': '66M'
            },
            'hyperparameters': {
                'model_name': 'distilbert-base-uncased-finetuned-sst-2-english',
                'model_type': 'transformers',
                'framework': 'PyTorch',
                'max_length': 512
            }
        })
        
        models_to_create.append({
            'name': 'Twitter RoBERTa Sentiment',
            'description': 'Sentiment analysis model trained on 58M tweets. Classifies text as positive, negative, or neutral. Great for social media content.',
            'model_type': 'nlp',
            'version': '1.0.0',
            'status': 'active',
            'input_shape': {
                'text': 'string',
                'max_length': 512,
                'example': 'Just got my new phone! 📱'
            },
            'output_shape': {
                'sentiment': 'string (positive/negative/neutral)',
                'confidence': 'float (0-1)',
                'label': 'string'
            },
            'metrics': {
                'accuracy': 0.893,
                'dataset': 'Twitter (58M tweets)',
                'parameters': '125M'
            },
            'hyperparameters': {
                'model_name': 'cardiffnlp/twitter-roberta-base-sentiment',
                'model_type': 'transformers',
                'framework': 'PyTorch'
            }
        })
        
        models_to_create.append({
            'name': 'Emotion Detection Model',
            'description': 'Detects emotions in text: joy, sadness, anger, fear, surprise, disgust, and neutral. Based on DistilRoBERTa.',
            'model_type': 'nlp',
            'version': '1.0.0',
            'status': 'active',
            'input_shape': {
                'text': 'string',
                'example': 'I am so happy today!'
            },
            'output_shape': {
                'emotion': 'string',
                'confidence': 'float',
                'all_emotions': 'dict'
            },
            'metrics': {
                'accuracy': 0.66,
                'dataset': 'Unified Emotion Dataset',
                'emotions': ['joy', 'sadness', 'anger', 'fear', 'surprise', 'disgust', 'neutral']
            },
            'hyperparameters': {
                'model_name': 'j-hartmann/emotion-english-distilroberta-base',
                'model_type': 'transformers',
                'framework': 'PyTorch'
            }
        })
        
        models_to_create.append({
            'name': 'Zero-Shot Text Classifier',
            'description': 'Classify text into ANY custom categories without training. Powered by BART-large-MNLI. Perfect for flexible categorization.',
            'model_type': 'nlp',
            'version': '1.0.0',
            'status': 'active',
            'input_shape': {
                'text': 'string',
                'candidate_labels': 'array of strings',
                'example': {
                    'text': 'I love programming!',
                    'candidate_labels': ['technology', 'sports', 'politics', 'entertainment']
                }
            },
            'output_shape': {
                'predictions': 'array of {label, score}',
                'top_label': 'string',
                'top_score': 'float'
            },
            'metrics': {
                'accuracy': 0.917,
                'dataset': 'MultiNLI',
                'parameters': '406M'
            },
            'hyperparameters': {
                'model_name': 'facebook/bart-large-mnli',
                'model_type': 'transformers',
                'framework': 'PyTorch',
                'task': 'zero-shot-classification'
            }
        })
        
        created_count = 0
        for model_data in models_to_create:
            if not MLModel.objects.filter(name=model_data['name']).exists():
                MLModel.objects.create(created_by=admin_user, **model_data)
                self.stdout.write(
                    self.style.SUCCESS(f'✓ Created: {model_data["name"]}')
                )
                created_count += 1
            else:
                self.stdout.write(
                    self.style.WARNING(f'○ Already exists: {model_data["name"]}')
                )
        
        self.stdout.write(self.style.SUCCESS(f'\n{"="*60}'))
        self.stdout.write(self.style.SUCCESS(f'Successfully loaded {created_count} pre-trained models!'))
        self.stdout.write(self.style.SUCCESS(f'Total models in database: {MLModel.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'{"="*60}\n'))
        
        self.stdout.write('📝 Usage Examples:\n')
        self.stdout.write('   • Test in Swagger UI: http://localhost:8000/swagger/')
        self.stdout.write('   • View models: http://localhost:8000/admin/')
        self.stdout.write('   • API endpoint: POST /api/v1/predict/\n')
