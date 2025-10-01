from django.db import models
from django.conf import settings
from core.models import TimeStampedModel

class Order(TimeStampedModel):
    class OrderStatus(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        PAID = 'PAID', 'Paid'
        CANCELLED = 'CANCELLED', 'Cancelled'
        REFUNDED = 'REFUNDED', 'Refunded'

    class FulfillmentStatus(models.TextChoices):
        UNFULFILLED = 'UNFULFILLED', 'Unfulfilled'
        PARTIAL = 'PARTIAL', 'Partially Fulfilled'
        FULFILLED = 'FULFILLED', 'Fulfilled'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='orders', on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField(max_length=20, choices=OrderStatus.choices, default=OrderStatus.PENDING)
    fulfillment_status = models.CharField(max_length=20, choices=FulfillmentStatus.choices, default=FulfillmentStatus.UNFULFILLED)

    currency = models.CharField(max_length=3, default='INR')
    subtotal_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    shipping_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    coupon_code = models.CharField(max_length=50, blank=True)

    ship_full_name = models.CharField(max_length=120)
    ship_phone = models.CharField(max_length=30)
    ship_line1 = models.CharField(max_length=255)
    ship_line2 = models.CharField(max_length=255, blank=True)
    ship_city = models.CharField(max_length=120)
    ship_state = models.CharField(max_length=120, blank=True)
    ship_postal_code = models.CharField(max_length=20)
    ship_country_code = models.CharField(max_length=2, default='IN')

    notes = models.TextField(blank=True)

    class Meta:
        indexes = [models.Index(fields=['status']), models.Index(fields=['created_at'])]

    def __str__(self):
        return f"Order #{self.id} - {self.status}"

class OrderItem(TimeStampedModel):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey('catalog.Product', on_delete=models.PROTECT)
    variant = models.ForeignKey('catalog.ProductVariant', on_delete=models.PROTECT, null=True, blank=True)

    name = models.CharField(max_length=255)
    sku = models.CharField(max_length=64)
    attributes = models.JSONField(default=dict, blank=True)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    quantity = models.PositiveIntegerField()
    line_total = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        indexes = [models.Index(fields=['order'])]

    def __str__(self):
        return f"{self.name} x{self.quantity}"
