from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import Prediction
import logging

logger = logging.getLogger(__name__)

@receiver(post_save, sender=Prediction)
def prediction_post_save(sender, instance, created, **kwargs):
    if created:
        logger.info(f"New prediction created: {instance.id}")
    
    if instance.status == 'completed' and instance.completed_at:
        instance.model.increment_prediction_count()
        logger.info(f"Prediction {instance.id} completed in {instance.processing_time}s")

@receiver(post_delete, sender=Prediction)
def prediction_post_delete(sender, instance, **kwargs):
    logger.info(f"Prediction {instance.id} deleted")
