from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status
from ml_models.models import MLModel
import uuid


class AuthenticationTest(TestCase):
    
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123',
            email='test@example.com'
        )
    
    def test_obtain_token(self):
        response = self.client.post('/api/v1/auth/token/', {
            'username': 'testuser',
            'password': 'testpass123'
        })
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
    
    def test_invalid_credentials(self):
        response = self.client.post('/api/v1/auth/token/', {
            'username': 'testuser',
            'password': 'wrongpassword'
        })
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class ModelAPITest(TestCase):
    
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)
        
        self.model = MLModel.objects.create(
            name='Test Model',
            description='Test Description',
            model_type='nlp',
            version='1.0.0',
            status='active',
            created_by=self.user
        )
    
    def test_list_models(self):
        response = self.client.get('/api/v1/models/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
    
    def test_retrieve_model(self):
        response = self.client.get(f'/api/v1/models/{self.model.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['name'], 'Test Model')
    
    def test_model_statistics(self):
        response = self.client.get(f'/api/v1/models/{self.model.id}/statistics/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('total_predictions', response.data)


class PredictionAPITest(TestCase):
    
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)
        
        self.model = MLModel.objects.create(
            name='Test NLP Model',
            model_type='nlp',
            version='1.0.0',
            status='active',
            created_by=self.user
        )
    
    def test_make_prediction(self):
        response = self.client.post('/api/v1/predict/', {
            'model_id': str(self.model.id),
            'input_data': {
                'text': 'This is a test'
            }
        })
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('output_data', response.data)
        self.assertEqual(response.data['status'], 'completed')
    
    def test_prediction_with_invalid_model(self):
        response = self.client.post('/api/v1/predict/', {
            'model_id': str(uuid.uuid4()),
            'input_data': {'text': 'test'}
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_batch_prediction(self):
        response = self.client.post('/api/v1/predict/batch/', {
            'model_id': str(self.model.id),
            'batch_data': [
                {'text': 'First test'},
                {'text': 'Second test'}
            ]
        })
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)


class HealthCheckTest(TestCase):
    
    def setUp(self):
        self.client = APIClient()
    
    def test_health_check(self):
        response = self.client.get('/api/v1/health/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['status'], 'healthy')
