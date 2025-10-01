from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from accounts.models import User
from django.utils.text import slugify
import base64
import uuid
from django.core.files.base import ContentFile
from django.conf import settings
from core.models import TimeStampedModel


class Category(TimeStampedModel):
    name = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    parent = models.ForeignKey(
        "self", null=True, blank=True, related_name="children", on_delete=models.CASCADE
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Categories"
        indexes = [models.Index(fields=["slug"])]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Product(TimeStampedModel):
    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=280, unique=True, blank=True)
    description = models.TextField(blank=True)
    category = models.ForeignKey(
        Category, related_name="products", on_delete=models.PROTECT
    )
    brand = models.CharField(max_length=120, blank=True)
    sku = models.CharField(max_length=64, unique=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default="INR")
    stock = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(
        User,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="created_products",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["slug"]), models.Index(fields=["sku"])]

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name)
            slug_candidate = base
            i = 1
            while (
                Product.objects.filter(slug=slug_candidate).exclude(pk=self.pk).exists()
            ):
                slug_candidate = f"{base}-{i}"
                i += 1
            self.slug = slug_candidate
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.sku})"


def product_image_upload_to(instance, filename):
    return f"products/{instance.product_id or 'new'}/{filename}"


class ProductImage(TimeStampedModel):
    product = models.ForeignKey(
        Product, related_name="images", on_delete=models.CASCADE
    )
    image = models.ImageField(upload_to=product_image_upload_to)
    alt_text = models.CharField(max_length=255, blank=True)
    is_primary = models.BooleanField(default=False)
    sort_order = models.PositiveIntegerField(default=0)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["sort_order", "id"]

    @classmethod
    def create_from_base64(cls, product, base64_string, alt_text='', is_primary=False):
        # Extract the file extension and data from the base64 string
        format, imgstr = base64_string.split(';base64,')
        ext = format.split('/')[-1]
        
        # Generate a unique filename
        filename = f"{uuid.uuid4()}.{ext}"
        
        # Create a Django ContentFile from the base64 data
        data = ContentFile(base64.b64decode(imgstr), name=filename)
        
        # Create and return the ProductImage instance
        return cls.objects.create(
            product=product,
            image=data,
            alt_text=alt_text,
            is_primary=is_primary,
            sort_order=product.images.count()
        )


# catalog/models.py
class ProductVariant(TimeStampedModel):
    product = models.ForeignKey(
        Product, related_name="variants", on_delete=models.CASCADE
    )
    sku = models.CharField(max_length=64, unique=True)
    attributes = models.JSONField(
        default=dict, blank=True
    )  # e.g. {"size": "M", "color": "Red"}
    price = models.DecimalField(max_digits=12, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        indexes = [
            models.Index(fields=["sku"]),
            models.Index(fields=["product"]),
            models.Index(fields=["is_active"]),  # optional, helpful for queries
        ]

    def __str__(self):
        return f"{self.product.name} - {self.sku}"


# catalog/models.py


class Review(TimeStampedModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="reviews", on_delete=models.CASCADE
    )
    product = models.ForeignKey(
        Product, related_name="reviews", on_delete=models.CASCADE
    )
    rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    title = models.CharField(max_length=200, blank=True)
    body = models.TextField(blank=True)
    is_approved = models.BooleanField(default=False)

    class Meta:
        indexes = [models.Index(fields=["product"]), models.Index(fields=["rating"])]
        constraints = [
            # OPTIONAL: limit to one review per user per product (remove if you want multiple)
            models.UniqueConstraint(
                fields=["user", "product"], name="uniq_review_user_product"
            ),
        ]

    def __str__(self):
        return f"Review: {self.product.name} ({self.rating}/5)"
