import logging
from typing import Dict, Any, Optional
from transformers import (
    AutoTokenizer, 
    AutoModelForSequenceClassification,
    pipeline
)
import torch

logger = logging.getLogger(__name__)


class HuggingFaceModelLoader:
    
    def __init__(self):
        self.loaded_models = {}
    
    def load_sentiment_model(self, model_name: str = "distilbert-base-uncased-finetuned-sst-2-english") -> Dict[str, Any]:
        try:
            if model_name in self.loaded_models:
                logger.info(f"Model {model_name} already loaded, using cached version")
                return self.loaded_models[model_name]
            
            logger.info(f"Loading Hugging Face model: {model_name}")
            
            sentiment_pipeline = pipeline(
                "sentiment-analysis",
                model=model_name,
                device=-1
            )
            
            tokenizer = AutoTokenizer.from_pretrained(model_name)
            model = AutoModelForSequenceClassification.from_pretrained(model_name)
            
            model_data = {
                'pipeline': sentiment_pipeline,
                'tokenizer': tokenizer,
                'model': model,
                'model_name': model_name
            }
            
            self.loaded_models[model_name] = model_data
            logger.info(f"Successfully loaded model: {model_name}")
            
            return model_data
            
        except Exception as e:
            logger.error(f"Error loading model {model_name}: {str(e)}")
            raise
    
    def predict_sentiment(self, text: str, model_name: str = "distilbert-base-uncased-finetuned-sst-2-english") -> Dict[str, Any]:
        try:
            model_data = self.load_sentiment_model(model_name)
            pipeline = model_data['pipeline']
            
            result = pipeline(text)[0]
            
            sentiment = result['label'].lower()
            confidence = result['score']
            
            return {
                'text': text,
                'sentiment': sentiment,
                'confidence': round(confidence, 4),
                'label': result['label'],
                'model': model_name,
                'analysis': f"The text expresses {sentiment} sentiment with {confidence:.2%} confidence"
            }
            
        except Exception as e:
            logger.error(f"Error predicting sentiment: {str(e)}")
            raise
    
    def load_text_classification_model(self, model_name: str) -> Dict[str, Any]:
        try:
            logger.info(f"Loading text classification model: {model_name}")
            
            classifier = pipeline("text-classification", model=model_name)
            tokenizer = AutoTokenizer.from_pretrained(model_name)
            
            return {
                'pipeline': classifier,
                'tokenizer': tokenizer,
                'model_name': model_name
            }
            
        except Exception as e:
            logger.error(f"Error loading model {model_name}: {str(e)}")
            raise
    
    def load_zero_shot_model(self, model_name: str = "facebook/bart-large-mnli") -> Dict[str, Any]:
        try:
            logger.info(f"Loading zero-shot model: {model_name}")
            
            classifier = pipeline("zero-shot-classification", model=model_name)
            
            return {
                'pipeline': classifier,
                'model_name': model_name
            }
            
        except Exception as e:
            logger.error(f"Error loading zero-shot model: {str(e)}")
            raise
    
    def predict_zero_shot(
        self, 
        text: str, 
        candidate_labels: list,
        model_name: str = "facebook/bart-large-mnli"
    ) -> Dict[str, Any]:
        try:
            model_data = self.load_zero_shot_model(model_name)
            classifier = model_data['pipeline']
            
            result = classifier(text, candidate_labels)
            
            return {
                'text': text,
                'predictions': [
                    {
                        'label': label,
                        'score': round(score, 4)
                    }
                    for label, score in zip(result['labels'], result['scores'])
                ],
                'top_label': result['labels'][0],
                'top_score': round(result['scores'][0], 4)
            }
            
        except Exception as e:
            logger.error(f"Error in zero-shot prediction: {str(e)}")
            raise


class PretrainedModels:
    
    SENTIMENT_MODELS = {
        'distilbert_sst2': {
            'name': 'distilbert-base-uncased-finetuned-sst-2-english',
            'description': 'Fast and accurate sentiment analysis (positive/negative)',
            'task': 'sentiment-analysis',
            'language': 'English'
        },
        'twitter_roberta': {
            'name': 'cardiffnlp/twitter-roberta-base-sentiment',
            'description': 'Sentiment analysis trained on tweets (positive/negative/neutral)',
            'task': 'sentiment-analysis',
            'language': 'English'
        }
    }
    
    TEXT_CLASSIFICATION = {
        'emotion': {
            'name': 'j-hartmann/emotion-english-distilroberta-base',
            'description': 'Emotion detection (joy, sadness, anger, fear, surprise, disgust)',
            'task': 'text-classification',
            'language': 'English'
        },
        'spam': {
            'name': 'mrm8488/bert-tiny-finetuned-sms-spam-detection',
            'description': 'Spam detection for text messages',
            'task': 'text-classification',
            'language': 'English'
        }
    }
    
    ZERO_SHOT = {
        'bart_mnli': {
            'name': 'facebook/bart-large-mnli',
            'description': 'Zero-shot classification for any custom labels',
            'task': 'zero-shot-classification',
            'language': 'English'
        }
    }
    
    @classmethod
    def get_model_info(cls, model_key: str) -> Optional[Dict[str, str]]:
        all_models = {
            **cls.SENTIMENT_MODELS,
            **cls.TEXT_CLASSIFICATION,
            **cls.ZERO_SHOT
        }
        return all_models.get(model_key)
    
    @classmethod
    def list_all_models(cls) -> Dict[str, Dict]:
        return {
            'sentiment_analysis': cls.SENTIMENT_MODELS,
            'text_classification': cls.TEXT_CLASSIFICATION,
            'zero_shot': cls.ZERO_SHOT
        }
