from django.db import models
from core.models import TimeStampedModel

class PaymentTransaction(TimeStampedModel):
    class Status(models.TextChoices):
        INITIATED = 'INITIATED', 'Initiated'
        SUCCESS = 'SUCCESS', 'Success'
        FAILED = 'FAILED', 'Failed'
        REFUNDED = 'REFUNDED', 'Refunded'

    order = models.ForeignKey('orders.Order', related_name='payments', on_delete=models.CASCADE)
    provider = models.CharField(max_length=50)
    transaction_id = models.CharField(max_length=120, db_index=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=3, default='INR')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.INITIATED)
    raw_response = models.JSONField(default=dict, blank=True)

    class Meta:
        indexes = [models.Index(fields=['provider', 'transaction_id'])]

    def __str__(self):
        return f"{self.provider} {self.transaction_id} ({self.status})"
