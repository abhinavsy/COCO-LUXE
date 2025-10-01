from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ProductViewSet, 
    CategoryViewSet, 
    ProductVariantViewSet,
    ReviewViewSet,
    PendingReviewViewSet
)

# Admin API
admin_router = DefaultRouter()
admin_router.register("categories", CategoryViewSet, basename="admin-categories")
admin_router.register("products", ProductViewSet, basename="admin-products")
admin_router.register("reviews/pending", PendingReviewViewSet, basename="pending-reviews")

# Register product variants and reviews with product lookup
admin_router.register("products/(?P<product_slug>[^/.]+)/variants", ProductVariantViewSet, basename='product-variants')
admin_router.register("products/(?P<product_slug>[^/.]+)/reviews", ReviewViewSet, basename='product-reviews')

# Public API
public_router = DefaultRouter()
public_router.register("products", ProductViewSet, basename="catalog-products")

urlpatterns = [
    # Admin API endpoints
    path("admin/", include(admin_router.urls)),
    
    # Public API endpoints
    path("catalog/", include(public_router.urls)),
]
