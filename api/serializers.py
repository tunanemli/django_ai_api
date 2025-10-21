from rest_framework import serializers
from ml_models.models import MLModel, Prediction, ModelFeedback
from django.contrib.auth.models import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']
        read_only_fields = ['id']


class MLModelSerializer(serializers.ModelSerializer):
    created_by = UserSerializer(read_only=True)
    
    class Meta:
        model = MLModel
        fields = [
            'id', 'name', 'description', 'model_type', 'version', 'status',
            'input_shape', 'output_shape', 'metrics', 'hyperparameters',
            'total_predictions', 'last_used_at', 'created_by', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'total_predictions', 'last_used_at', 'created_at', 'updated_at']


class MLModelListSerializer(serializers.ModelSerializer):
    class Meta:
        model = MLModel
        fields = ['id', 'name', 'model_type', 'version', 'status', 'total_predictions', 'created_at']


class PredictionInputSerializer(serializers.Serializer):
    model_id = serializers.UUIDField()
    input_data = serializers.JSONField()
    
    def validate_model_id(self, value):
        try:
            model = MLModel.objects.get(id=value, status='active')
        except MLModel.DoesNotExist:
            raise serializers.ValidationError("Model not found or inactive")
        return value


class PredictionSerializer(serializers.ModelSerializer):
    model = MLModelListSerializer(read_only=True)
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Prediction
        fields = [
            'id', 'model', 'user', 'input_data', 'output_data',
            'confidence_score', 'status', 'error_message', 'processing_time',
            'created_at', 'completed_at', 'client_ip', 'user_agent'
        ]
        read_only_fields = [
            'id', 'output_data', 'confidence_score', 'status', 'error_message',
            'processing_time', 'created_at', 'completed_at'
        ]


class PredictionDetailSerializer(serializers.ModelSerializer):
    model = MLModelSerializer(read_only=True)
    user = UserSerializer(read_only=True)
    has_feedback = serializers.SerializerMethodField()
    
    class Meta:
        model = Prediction
        fields = [
            'id', 'model', 'user', 'input_data', 'output_data',
            'confidence_score', 'status', 'error_message', 'processing_time',
            'created_at', 'completed_at', 'client_ip', 'user_agent', 'has_feedback'
        ]
    
    def get_has_feedback(self, obj):
        return hasattr(obj, 'feedback')


class ModelFeedbackSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = ModelFeedback
        fields = [
            'id', 'prediction', 'user', 'rating', 'comment',
            'is_correct', 'correct_output', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate_rating(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError("Rating must be between 1 and 5")
        return value


class ModelStatisticsSerializer(serializers.Serializer):
    model_name = serializers.CharField()
    model_version = serializers.CharField()
    total_predictions = serializers.IntegerField()
    completed_predictions = serializers.IntegerField()
    failed_predictions = serializers.IntegerField()
    success_rate = serializers.FloatField()
    avg_processing_time = serializers.FloatField()
    avg_confidence = serializers.FloatField()


class BatchPredictionInputSerializer(serializers.Serializer):
    model_id = serializers.UUIDField()
    batch_data = serializers.ListField(
        child=serializers.JSONField(),
        max_length=100,
        min_length=1
    )
    
    def validate_model_id(self, value):
        try:
            model = MLModel.objects.get(id=value, status='active')
        except MLModel.DoesNotExist:
            raise serializers.ValidationError("Model not found or inactive")
        return value
    
    def validate_batch_data(self, value):
        if len(value) > 100:
            raise serializers.ValidationError("Maximum batch size is 100")
        return value
