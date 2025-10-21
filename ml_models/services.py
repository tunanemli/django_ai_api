import time
import logging
from typing import Dict, Any, Optional
from django.utils import timezone
from django.core.cache import cache
import numpy as np

from .models import MLModel, Prediction
from .model_loader import HuggingFaceModelLoader

logger = logging.getLogger(__name__)


class MLModelService:
    
    def __init__(self):
        self.loaded_models = {}
        self.hf_loader = HuggingFaceModelLoader()
    
    def load_model(self, model_id: str) -> Optional[Any]:
        cache_key = f"ml_model_{model_id}"
        model = cache.get(cache_key)
        
        if model:
            logger.info(f"Model {model_id} loaded from cache")
            return model
        
        try:
            ml_model = MLModel.objects.get(id=model_id, status='active')
            
            if ml_model.model_type == 'nlp':
                model = self._load_nlp_model(ml_model)
            else:
                model = self._load_generic_model(ml_model)
            
            cache.set(cache_key, model, 3600)
            logger.info(f"Model {model_id} loaded and cached")
            
            return model
            
        except MLModel.DoesNotExist:
            logger.error(f"Model {model_id} not found")
            return None
        except Exception as e:
            logger.error(f"Error loading model {model_id}: {str(e)}")
            return None
    
    def _load_nlp_model(self, ml_model: MLModel) -> Any:
        try:
            model_name = ml_model.hyperparameters.get('model_name')
            
            if not model_name:
                logger.warning("No model_name in hyperparameters, using default")
                return {'model': None, 'model_name': None}
            
            if 'sentiment' in model_name.lower() or 'sst' in model_name.lower():
                return self.hf_loader.load_sentiment_model(model_name)
            else:
                return self.hf_loader.load_text_classification_model(model_name)
                
        except Exception as e:
            logger.error(f"Error loading NLP model: {str(e)}")
            return {'model': None, 'model_name': model_name}
    
    def _load_generic_model(self, ml_model: MLModel) -> Any:
        return {'model': None}
    
    def make_prediction(
        self,
        model_id: str,
        input_data: Dict[str, Any],
        user=None,
        client_ip: str = None,
        user_agent: str = None
    ) -> Prediction:
        ml_model = MLModel.objects.get(id=model_id)
        prediction = Prediction.objects.create(
            model=ml_model,
            user=user,
            input_data=input_data,
            status='processing',
            client_ip=client_ip,
            user_agent=user_agent
        )
        
        start_time = time.time()
        
        try:
            model = self.load_model(model_id)
            
            if model is None:
                raise Exception("Failed to load model")
            
            if ml_model.model_type == 'nlp':
                result = self._predict_nlp(model, input_data)
            elif ml_model.model_type == 'classification':
                result = self._predict_classification(model, input_data)
            elif ml_model.model_type == 'regression':
                result = self._predict_regression(model, input_data)
            else:
                result = self._predict_generic(model, input_data)
            
            processing_time = time.time() - start_time
            prediction.output_data = result
            prediction.confidence_score = result.get('confidence', None)
            prediction.status = 'completed'
            prediction.processing_time = processing_time
            prediction.completed_at = timezone.now()
            prediction.save()
            
            logger.info(f"Prediction {prediction.id} completed successfully")
            
        except Exception as e:
            processing_time = time.time() - start_time
            prediction.status = 'failed'
            prediction.error_message = str(e)
            prediction.processing_time = processing_time
            prediction.save()
            
            logger.error(f"Prediction {prediction.id} failed: {str(e)}")
        
        return prediction
    
    def _predict_nlp(self, model: Dict, input_data: Dict[str, Any]) -> Dict[str, Any]:
        text = input_data.get('text', '')
        
        if not text:
            raise ValueError("Text input is required")
        
        try:
            if 'pipeline' in model and model['pipeline']:
                pipeline = model['pipeline']
                model_name = model.get('model_name', 'unknown')
                
                if 'candidate_labels' in input_data:
                    candidate_labels = input_data['candidate_labels']
                    result = self.hf_loader.predict_zero_shot(
                        text, 
                        candidate_labels,
                        model_name
                    )
                    return result
                else:
                    result = pipeline(text)[0]
                    
                    return {
                        'text': text,
                        'label': result['label'],
                        'sentiment': result['label'].lower(),
                        'confidence': round(result['score'], 4),
                        'model': model_name,
                        'analysis': f"Classification: {result['label']} with {result['score']:.2%} confidence"
                    }
            else:
                return {
                    'text': text,
                    'sentiment': 'positive',
                    'confidence': 0.85,
                    'tokens': len(text.split()),
                    'analysis': 'Demo prediction (model not loaded)',
                    'note': 'Load a real model using: python manage.py load_pretrained_models'
                }
                
        except Exception as e:
            logger.error(f"Error in NLP prediction: {str(e)}")
            raise
    
    def _predict_classification(self, model: Dict, input_data: Dict[str, Any]) -> Dict[str, Any]:
        return {
            'class': 'class_1',
            'confidence': 0.92,
            'probabilities': {
                'class_1': 0.92,
                'class_2': 0.05,
                'class_3': 0.03
            }
        }
    
    def _predict_regression(self, model: Dict, input_data: Dict[str, Any]) -> Dict[str, Any]:
        return {
            'value': 42.5,
            'confidence_interval': [40.0, 45.0]
        }
    
    def _predict_generic(self, model: Dict, input_data: Dict[str, Any]) -> Dict[str, Any]:
        return {
            'result': 'prediction_result',
            'confidence': 0.75
        }


class ModelMetricsService:
    
    @staticmethod
    def get_model_statistics(model_id: str) -> Dict[str, Any]:
        try:
            model = MLModel.objects.get(id=model_id)
            predictions = model.predictions.all()
            
            total_predictions = predictions.count()
            completed = predictions.filter(status='completed').count()
            failed = predictions.filter(status='failed').count()
            
            completed_predictions = predictions.filter(
                status='completed',
                processing_time__isnull=False
            )
            
            avg_processing_time = 0
            if completed_predictions.exists():
                avg_processing_time = completed_predictions.aggregate(
                    avg=models.Avg('processing_time')
                )['avg']
            
            predictions_with_confidence = completed_predictions.filter(
                confidence_score__isnull=False
            )
            
            avg_confidence = 0
            if predictions_with_confidence.exists():
                avg_confidence = predictions_with_confidence.aggregate(
                    avg=models.Avg('confidence_score')
                )['avg']
            
            return {
                'model_name': model.name,
                'model_version': model.version,
                'total_predictions': total_predictions,
                'completed_predictions': completed,
                'failed_predictions': failed,
                'success_rate': (completed / total_predictions * 100) if total_predictions > 0 else 0,
                'avg_processing_time': round(avg_processing_time, 3) if avg_processing_time else 0,
                'avg_confidence': round(avg_confidence, 3) if avg_confidence else 0,
            }
            
        except MLModel.DoesNotExist:
            return None


from django.db import models
