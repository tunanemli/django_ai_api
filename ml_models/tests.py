from django.test import TestCase
from django.contrib.auth.models import User
from .models import MLModel, Prediction, ModelFeedback
from .services import MLModelService, ModelMetricsService


class MLModelTest(TestCase):
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
    
    def test_create_model(self):
        model = MLModel.objects.create(
            name='Test Model',
            description='Test Description',
            model_type='nlp',
            version='1.0.0',
            status='active',
            created_by=self.user
        )
        self.assertEqual(model.name, 'Test Model')
        self.assertEqual(model.total_predictions, 0)
    
    def test_increment_prediction_count(self):
        model = MLModel.objects.create(
            name='Test Model',
            model_type='nlp',
            created_by=self.user
        )
        initial_count = model.total_predictions
        model.increment_prediction_count()
        self.assertEqual(model.total_predictions, initial_count + 1)
        self.assertIsNotNone(model.last_used_at)


class PredictionTest(TestCase):
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.model = MLModel.objects.create(
            name='Test Model',
            model_type='nlp',
            created_by=self.user
        )
    
    def test_create_prediction(self):
        prediction = Prediction.objects.create(
            model=self.model,
            user=self.user,
            input_data={'text': 'test'},
            status='pending'
        )
        self.assertEqual(prediction.status, 'pending')
        self.assertIsNone(prediction.output_data)
    
    def test_complete_prediction(self):
        prediction = Prediction.objects.create(
            model=self.model,
            user=self.user,
            input_data={'text': 'test'},
            status='processing'
        )
        prediction.status = 'completed'
        prediction.output_data = {'result': 'positive'}
        prediction.confidence_score = 0.95
        prediction.save()
        
        self.assertEqual(prediction.status, 'completed')
        self.assertIsNotNone(prediction.output_data)


class ModelFeedbackTest(TestCase):
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.model = MLModel.objects.create(
            name='Test Model',
            model_type='nlp',
            created_by=self.user
        )
        self.prediction = Prediction.objects.create(
            model=self.model,
            user=self.user,
            input_data={'text': 'test'},
            status='completed',
            output_data={'result': 'positive'}
        )
    
    def test_create_feedback(self):
        feedback = ModelFeedback.objects.create(
            prediction=self.prediction,
            user=self.user,
            rating=5,
            comment='Great prediction!',
            is_correct=True
        )
        self.assertEqual(feedback.rating, 5)
        self.assertTrue(feedback.is_correct)


class MLModelServiceTest(TestCase):
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.model = MLModel.objects.create(
            name='Test NLP Model',
            model_type='nlp',
            status='active',
            created_by=self.user
        )
        self.service = MLModelService()
    
    def test_make_prediction(self):
        prediction = self.service.make_prediction(
            model_id=str(self.model.id),
            input_data={'text': 'This is a test'},
            user=self.user
        )
        self.assertEqual(prediction.status, 'completed')
        self.assertIsNotNone(prediction.output_data)
        self.assertIsNotNone(prediction.processing_time)


class ModelMetricsServiceTest(TestCase):
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.model = MLModel.objects.create(
            name='Test Model',
            model_type='nlp',
            status='active',
            created_by=self.user
        )
        
        for i in range(5):
            Prediction.objects.create(
                model=self.model,
                user=self.user,
                input_data={'text': f'test {i}'},
                output_data={'result': 'positive'},
                status='completed',
                processing_time=0.1 + (i * 0.01)
            )
    
    def test_get_model_statistics(self):
        stats = ModelMetricsService.get_model_statistics(str(self.model.id))
        self.assertIsNotNone(stats)
        self.assertEqual(stats['total_predictions'], 5)
        self.assertEqual(stats['completed_predictions'], 5)
        self.assertGreater(stats['avg_processing_time'], 0)
