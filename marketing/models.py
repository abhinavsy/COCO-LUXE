from django.db import models
from django.conf import settings
from core.models import TimeStampedModel

class Coupon(TimeStampedModel):
    class DiscountType(models.TextChoices):
        FIXED = 'FIXED', 'Fixed Amount'
        PERCENT = 'PERCENT', 'Percentage'

    code = models.CharField(max_length=50, unique=True)
    discount_type = models.CharField(max_length=10, choices=DiscountType.choices, default=DiscountType.FIXED)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    max_uses = models.PositiveIntegerField(default=0)  # 0 = unlimited
    used_count = models.PositiveIntegerField(default=0)
    starts_at = models.DateTimeField(null=True, blank=True)
    ends_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        indexes = [models.Index(fields=['code'])]

    def __str__(self):
        return self.code

class Wishlist(TimeStampedModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='wishlists', on_delete=models.CASCADE)
    product = models.ForeignKey('catalog.Product', related_name='wishlisted_by', on_delete=models.CASCADE)

    class Meta:
        unique_together = ('user', 'product')
