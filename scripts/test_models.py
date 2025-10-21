import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.development')
django.setup()

from ml_models.model_loader import HuggingFaceModelLoader, PretrainedModels


def test_sentiment_model():
    print("\n" + "="*60)
    print("🎯 Testing Sentiment Analysis Model")
    print("="*60)
    
    loader = HuggingFaceModelLoader()
    
    test_texts = [
        "This product is absolutely amazing! I love it!",
        "Worst purchase ever. Very disappointed.",
        "It's okay, nothing special."
    ]
    
    for text in test_texts:
        print(f"\n📝 Text: {text}")
        result = loader.predict_sentiment(text)
        print(f"   Sentiment: {result['sentiment']}")
        print(f"   Confidence: {result['confidence']}")
        print(f"   Analysis: {result['analysis']}")


def test_zero_shot_model():
    print("\n" + "="*60)
    print("🎨 Testing Zero-Shot Classification")
    print("="*60)
    
    loader = HuggingFaceModelLoader()
    
    test_cases = [
        {
            'text': "Python is a great programming language",
            'labels': ["technology", "sports", "politics", "entertainment"]
        },
        {
            'text': "I scored a goal in yesterday's match",
            'labels': ["technology", "sports", "politics", "entertainment"]
        },
        {
            'text': "The new movie trailer looks exciting",
            'labels': ["technology", "sports", "politics", "entertainment"]
        }
    ]
    
    for case in test_cases:
        print(f"\n📝 Text: {case['text']}")
        print(f"   Categories: {', '.join(case['labels'])}")
        result = loader.predict_zero_shot(case['text'], case['labels'])
        print(f"   ✓ Top Prediction: {result['top_label']} ({result['top_score']:.2%})")
        print(f"   All predictions:")
        for pred in result['predictions'][:3]:
            print(f"      - {pred['label']}: {pred['score']:.2%}")


def list_available_models():
    print("\n" + "="*60)
    print("📦 Available Pre-trained Models")
    print("="*60)
    
    all_models = PretrainedModels.list_all_models()
    
    for category, models in all_models.items():
        print(f"\n{category.upper().replace('_', ' ')}:")
        for key, info in models.items():
            print(f"\n  {key}:")
            print(f"    Name: {info['name']}")
            print(f"    Description: {info['description']}")
            print(f"    Task: {info['task']}")
            print(f"    Language: {info['language']}")


def main():
    print("\n" + "="*60)
    print("🚀 Pre-trained Models Test Suite")
    print("="*60)
    
    try:
        list_available_models()
        test_sentiment_model()
        test_zero_shot_model()
        
        print("\n" + "="*60)
        print("✅ All tests completed successfully!")
        print("="*60)
        print("\n💡 Next steps:")
        print("   1. Load models into database: python manage.py load_pretrained_models")
        print("   2. Test via API: http://localhost:8000/swagger/")
        print("   3. View admin panel: http://localhost:8000/admin/")
        print()
        
    except Exception as e:
        print("\n" + "="*60)
        print(f"❌ Error: {str(e)}")
        print("="*60)
        print("\n💡 Troubleshooting:")
        print("   - Make sure transformers is installed: pip install transformers")
        print("   - Check internet connection (models will be downloaded)")
        print("   - Try: pip install --upgrade transformers torch")
        print()


if __name__ == '__main__':
    main()
