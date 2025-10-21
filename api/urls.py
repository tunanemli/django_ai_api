from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView,
)
from .views import (
    MLModelViewSet,
    PredictionViewSet,
    PredictView,
    BatchPredictView,
    ModelFeedbackViewSet,
    HealthCheckView,
)

router = DefaultRouter()
router.register(r'models', MLModelViewSet, basename='model')
router.register(r'predictions', PredictionViewSet, basename='prediction')
router.register(r'feedback', ModelFeedbackViewSet, basename='feedback')

urlpatterns = [
    path('health/', HealthCheckView.as_view(), name='health-check'),
    path('auth/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('auth/token/verify/', TokenVerifyView.as_view(), name='token_verify'),
    path('predict/', PredictView.as_view(), name='predict'),
    path('predict/batch/', BatchPredictView.as_view(), name='batch-predict'),
    path('', include(router.urls)),
]

