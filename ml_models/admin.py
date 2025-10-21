from django.contrib import admin
from .models import MLModel, Prediction, ModelFeedback

@admin.register(MLModel)
class MLModelAdmin(admin.ModelAdmin):
    list_display = ['name', 'model_type', 'version', 'status', 'total_predictions', 'created_at']
    list_filter = ['status', 'model_type', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['id', 'created_at', 'updated_at', 'total_predictions', 'last_used_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description', 'model_type', 'version', 'status')
        }),
        ('Model Configuration', {
            'fields': ('model_file', 'input_shape', 'output_shape', 'metrics', 'hyperparameters')
        }),
        ('Tracking', {
            'fields': ('created_by', 'created_at', 'updated_at', 'total_predictions', 'last_used_at')
        }),
    )

@admin.register(Prediction)
class PredictionAdmin(admin.ModelAdmin):
    list_display = ['id', 'model', 'user', 'status', 'processing_time', 'created_at']
    list_filter = ['status', 'model', 'created_at']
    search_fields = ['id', 'model__name', 'user__username']
    readonly_fields = ['id', 'created_at', 'completed_at']
    
    fieldsets = (
        ('Prediction Info', {
            'fields': ('id', 'model', 'user', 'status')
        }),
        ('Data', {
            'fields': ('input_data', 'output_data', 'confidence_score')
        }),
        ('Performance', {
            'fields': ('processing_time', 'error_message')
        }),
        ('Metadata', {
            'fields': ('client_ip', 'user_agent', 'created_at', 'completed_at')
        }),
    )

@admin.register(ModelFeedback)
class ModelFeedbackAdmin(admin.ModelAdmin):
    list_display = ['id', 'prediction', 'rating', 'is_correct', 'created_at']
    list_filter = ['rating', 'is_correct', 'created_at']
    search_fields = ['prediction__id', 'comment']
    readonly_fields = ['id', 'created_at', 'updated_at']
