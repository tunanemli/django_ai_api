import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.development')
django.setup()

from django.contrib.auth.models import User
from ml_models.models import MLModel

def load_test_examples():
    print("\n" + "="*60)
    print("📝 Test Örnekleri Yükleniyor...")
    print("="*60 + "\n")
    
    try:
        admin_user = User.objects.get(username='admin')
    except User.DoesNotExist:
        print("❌ Admin kullanıcısı bulunamadı!")
        print("Önce şunu çalıştır: python manage.py createsuperuser")
        return
    
    examples = [
        {
            'name': 'Pozitif Yorum Test Modeli',
            'description': 'Pozitif müşteri yorumlarını test etmek için basit model. Örnek: "Bu ürün harika!"',
            'model_type': 'nlp',
            'version': '1.0.0',
            'status': 'active',
            'input_shape': {
                'text': 'string',
                'örnek_1': 'Bu ürün harika! Çok beğendim.',
                'örnek_2': 'Mükemmel kalite, herkese tavsiye ederim!',
                'örnek_3': 'Fiyatına göre çok iyi, aldığıma değdi.'
            },
            'output_shape': {
                'sentiment': 'positive/negative',
                'confidence': 'float (0-1)'
            },
            'metrics': {'accuracy': 0.91},
            'hyperparameters': {
                'model_name': 'distilbert-base-uncased-finetuned-sst-2-english',
                'model_type': 'sentiment',
                'test_örnekleri': [
                    'Amazing product! Love it!',
                    'Great quality and fast shipping',
                    'Best purchase ever'
                ]
            }
        },
        {
            'name': 'Negatif Yorum Test Modeli',
            'description': 'Negatif yorumları test et. Örnek: "Berbat bir ürün"',
            'model_type': 'nlp',
            'version': '1.0.0',
            'status': 'active',
            'input_shape': {
                'text': 'string',
                'örnek_1': 'Çok kötü kalite, paramın hakkını vermiyor',
                'örnek_2': 'Berbat bir ürün, hiç memnun kalmadım',
                'örnek_3': 'Kesinlikle tavsiye etmem'
            },
            'output_shape': {
                'sentiment': 'positive/negative',
                'confidence': 'float'
            },
            'metrics': {'accuracy': 0.91},
            'hyperparameters': {
                'model_name': 'distilbert-base-uncased-finetuned-sst-2-english',
                'test_örnekleri': [
                    'Terrible product, waste of money',
                    'Very disappointed',
                    'Worst purchase ever'
                ]
            }
        },
        {
            'name': 'Sosyal Medya Sentiment',
            'description': 'Twitter/sosyal medya içeriği için. Emoji destekli!',
            'model_type': 'nlp',
            'version': '1.0.0',
            'status': 'active',
            'input_shape': {
                'text': 'string',
                'örnek_1': 'Just got my new phone! 📱 Love it!',
                'örnek_2': 'Waiting for my order... 😤',
                'örnek_3': 'Great customer service! 👍'
            },
            'output_shape': {
                'sentiment': 'positive/negative/neutral',
                'confidence': 'float'
            },
            'metrics': {'accuracy': 0.89},
            'hyperparameters': {
                'model_name': 'cardiffnlp/twitter-roberta-base-sentiment',
                'test_örnekleri': [
                    'OMG this is amazing! 🎉',
                    'Not bad, could be better 🤔',
                    'Worst experience ever 😡'
                ]
            }
        },
        {
            'name': 'Duygu Analizi (7 Duygu)',
            'description': 'Joy, sadness, anger, fear, surprise gibi duygular',
            'model_type': 'nlp',
            'version': '1.0.0',
            'status': 'active',
            'input_shape': {
                'text': 'string',
                'örnek_joy': 'I am so happy today!',
                'örnek_anger': 'This makes me really angry!',
                'örnek_sadness': 'I feel so sad and lonely',
                'örnek_fear': 'I am scared of what might happen',
                'örnek_surprise': 'Wow! I cant believe this!'
            },
            'output_shape': {
                'emotion': 'joy/sadness/anger/fear/surprise/disgust/neutral',
                'confidence': 'float'
            },
            'metrics': {'accuracy': 0.66},
            'hyperparameters': {
                'model_name': 'j-hartmann/emotion-english-distilroberta-base',
                'emotions': ['joy', 'sadness', 'anger', 'fear', 'surprise', 'disgust', 'neutral']
            }
        },
        {
            'name': 'Kategori Sınıflandırıcı',
            'description': 'Kendi kategorilerini belirle! candidate_labels kullan',
            'model_type': 'nlp',
            'version': '1.0.0',
            'status': 'active',
            'input_shape': {
                'text': 'string',
                'candidate_labels': 'array',
                'örnek_1': {
                    'text': 'Python is great for data science',
                    'candidate_labels': ['technology', 'sports', 'politics', 'food']
                },
                'örnek_2': {
                    'text': 'The new restaurant downtown is amazing',
                    'candidate_labels': ['food', 'technology', 'travel', 'sports']
                },
                'örnek_3': {
                    'text': 'Bugün maçta gol attım!',
                    'candidate_labels': ['spor', 'teknoloji', 'yemek', 'seyahat']
                }
            },
            'output_shape': {
                'predictions': 'array of {label, score}',
                'top_label': 'string',
                'top_score': 'float'
            },
            'metrics': {'accuracy': 0.917},
            'hyperparameters': {
                'model_name': 'facebook/bart-large-mnli',
                'task': 'zero-shot-classification',
                'nasıl_kullanılır': 'input_data içinde hem text hem de candidate_labels gönder'
            }
        }
    ]
    
    created = 0
    for example in examples:
        if not MLModel.objects.filter(name=example['name']).exists():
            MLModel.objects.create(created_by=admin_user, **example)
            print(f"✓ {example['name']}")
            created += 1
        else:
            print(f"○ {example['name']} (zaten var)")
    
    print("\n" + "="*60)
    print(f"✅ {created} yeni test modeli eklendi!")
    print(f"📊 Toplam model sayısı: {MLModel.objects.count()}")
    print("="*60 + "\n")
    
    print("🎯 Şimdi şunları yapabilirsin:")
    print("1. http://localhost:8000/swagger/ adresine git")
    print("2. POST /api/v1/auth/token/ ile token al")
    print("3. Authorize butonuna tıkla ve token'ı yapıştır")
    print("4. GET /api/v1/models/ ile modelleri gör")
    print("5. Model ID'yi kopyala")
    print("6. POST /api/v1/predict/ ile tahmin yap!")
    print()

if __name__ == '__main__':
    load_test_examples()

