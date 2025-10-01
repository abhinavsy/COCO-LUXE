from django.db import models
from django.conf import settings
from core.models import TimeStampedModel

class Cart(TimeStampedModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='carts', on_delete=models.SET_NULL, null=True, blank=True)
    session_key = models.CharField(max_length=64, null=True, blank=True, db_index=True)
    currency = models.CharField(max_length=3, default='INR')
    is_active = models.BooleanField(default=True)

    def __str__(self):
        who = getattr(self.user, 'username', None) if self.user_id else (self.session_key or 'guest')
        return f"Cart #{self.id} ({who})"

class CartItem(TimeStampedModel):
    cart = models.ForeignKey(Cart, related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey('catalog.Product', related_name='cart_items', on_delete=models.PROTECT)
    variant = models.ForeignKey('catalog.ProductVariant', related_name='cart_items', on_delete=models.PROTECT, null=True, blank=True)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    line_total = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        constraints = [
            models.CheckConstraint(
                check=(models.Q(variant__isnull=True) | models.Q(variant__product=models.F('product'))),
                name='cartitem_variant_belongs_to_product',
            )
        ]
