from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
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

    def clean(self):
        super().clean()
        if self.variant and self.variant.product_id != self.product_id:
            raise ValidationError({
                'variant': 'Variant must belong to the selected product.'
            })

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['cart', 'product', 'variant'],
                name='unique_cart_item'
            )
        ]
