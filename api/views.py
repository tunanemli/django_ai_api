from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from ml_models.models import MLModel, Prediction, ModelFeedback
from ml_models.services import MLModelService, ModelMetricsService
from .serializers import (
    MLModelSerializer, MLModelListSerializer,
    PredictionSerializer, PredictionDetailSerializer,
    PredictionInputSerializer, ModelFeedbackSerializer,
    ModelStatisticsSerializer, BatchPredictionInputSerializer
)
import logging

logger = logging.getLogger(__name__)


class MLModelViewSet(viewsets.ModelViewSet):
    queryset = MLModel.objects.all()
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'model_type']
    search_fields = ['name', 'description']
    ordering_fields = ['created_at', 'total_predictions', 'name']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return MLModelListSerializer
        return MLModelSerializer
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
    
    @swagger_auto_schema(
        method='get',
        responses={200: ModelStatisticsSerializer()}
    )
    @action(detail=True, methods=['get'])
    def statistics(self, request, pk=None):
        model = self.get_object()
        stats = ModelMetricsService.get_model_statistics(str(model.id))
        
        if stats is None:
            return Response(
                {'error': 'Statistics not available'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = ModelStatisticsSerializer(stats)
        return Response(serializer.data)
    
    @method_decorator(cache_page(60 * 5))
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)


class PredictionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Prediction.objects.all()
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['status', 'model']
    ordering_fields = ['created_at', 'processing_time']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.action == 'retrieve':
            return PredictionDetailSerializer
        return PredictionSerializer
    
    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return Prediction.objects.all()
        return Prediction.objects.filter(user=user)


class PredictView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    @swagger_auto_schema(
        request_body=PredictionInputSerializer,
        responses={
            200: PredictionDetailSerializer(),
            400: 'Bad Request',
            500: 'Internal Server Error'
        }
    )
    def post(self, request):
        serializer = PredictionInputSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )
        
        model_id = serializer.validated_data['model_id']
        input_data = serializer.validated_data['input_data']
        
        client_ip = self.get_client_ip(request)
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        
        ml_service = MLModelService()
        
        try:
            prediction = ml_service.make_prediction(
                model_id=str(model_id),
                input_data=input_data,
                user=request.user,
                client_ip=client_ip,
                user_agent=user_agent
            )
            
            result_serializer = PredictionDetailSerializer(prediction)
            
            if prediction.status == 'failed':
                return Response(
                    result_serializer.data,
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )
            
            return Response(result_serializer.data, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"Prediction error: {str(e)}")
            return Response(
                {'error': 'Prediction failed', 'detail': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class BatchPredictView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    @swagger_auto_schema(
        request_body=BatchPredictionInputSerializer,
        responses={
            200: PredictionSerializer(many=True),
            400: 'Bad Request',
            500: 'Internal Server Error'
        }
    )
    def post(self, request):
        serializer = BatchPredictionInputSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )
        
        model_id = serializer.validated_data['model_id']
        batch_data = serializer.validated_data['batch_data']
        
        client_ip = self.get_client_ip(request)
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        
        ml_service = MLModelService()
        predictions = []
        
        for input_data in batch_data:
            try:
                prediction = ml_service.make_prediction(
                    model_id=str(model_id),
                    input_data=input_data,
                    user=request.user,
                    client_ip=client_ip,
                    user_agent=user_agent
                )
                predictions.append(prediction)
            except Exception as e:
                logger.error(f"Batch prediction error: {str(e)}")
                continue
        
        result_serializer = PredictionSerializer(predictions, many=True)
        return Response(result_serializer.data, status=status.HTTP_200_OK)
    
    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class ModelFeedbackViewSet(viewsets.ModelViewSet):
    queryset = ModelFeedback.objects.all()
    serializer_class = ModelFeedbackSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['rating', 'is_correct']
    ordering = ['-created_at']
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return ModelFeedback.objects.all()
        return ModelFeedback.objects.filter(user=user)


class HealthCheckView(APIView):
    permission_classes = [permissions.AllowAny]
    
    @swagger_auto_schema(
        responses={200: openapi.Response('Health status', schema=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'status': openapi.Schema(type=openapi.TYPE_STRING),
                'version': openapi.Schema(type=openapi.TYPE_STRING),
            }
        ))}
    )
    def get(self, request):
        return Response({
            'status': 'healthy',
            'version': '1.0.0',
            'service': 'AI Model API'
        }, status=status.HTTP_200_OK)
