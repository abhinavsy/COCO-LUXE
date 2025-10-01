# E-commerce Models Split by App

Apps included:
- core (TimeStampedModel)
- accounts (User, Address)
- catalog (Category, Product, ProductImage, ProductVariant, Review)
- cart (Cart, CartItem)
- orders (Order, OrderItem)
- payments (PaymentTransaction)
- shipping (Shipment)
- marketing (Coupon, Wishlist)

## Install
Add to `INSTALLED_APPS` (order matters to resolve imports cleanly):

```
INSTALLED_APPS = [
    'core',
    'accounts',
    'catalog',
    'cart',
    'orders',
    'payments',
    'shipping',
    'marketing',
]

AUTH_USER_MODEL = 'accounts.User'
```

Then run migrations:

```
python manage.py makemigrations core accounts catalog cart orders payments shipping marketing
python manage.py migrate
```

> `ProductImage` stores only an `object_key` (for MinIO/S3). Handle uploads in your views/serializers and save the object key.
