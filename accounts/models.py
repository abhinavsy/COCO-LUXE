from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings
from core.models import TimeStampedModel


class User(AbstractUser):
    class Roles(models.TextChoices):
        CUSTOMER = "CUSTOMER", "Customer"
        STAFF = "STAFF", "Staff"
        OWNER = "OWNER", "Owner"

    role = models.CharField(
        max_length=20, choices=Roles.choices, default=Roles.CUSTOMER
    )

    def is_store_admin(self) -> bool:
        return self.role in {self.Roles.STAFF, self.Roles.OWNER}


class Address(TimeStampedModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="addresses",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )
    label = models.CharField(max_length=120, blank=True)
    full_name = models.CharField(max_length=120)
    phone = models.CharField(max_length=30)
    line1 = models.CharField(max_length=255)
    line2 = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=120)
    state = models.CharField(max_length=120, blank=True)
    postal_code = models.CharField(max_length=20)
    country_code = models.CharField(max_length=2, default="IN")
    is_default_billing = models.BooleanField(default=False)
    is_default_shipping = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.full_name} - {self.line1}, {self.city}"
