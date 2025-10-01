from rest_framework import viewsets, filters, status, mixins
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticatedOrReadOnly, IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend

from .models import Product, Category, ProductImage, ProductVariant, Review
from .serializers import (
    ProductSerializer, 
    CategorySerializer, 
    ProductImageSerializer,
    ProductVariantSerializer,
    ReviewSerializer
)
from .permissions import IsStoreAdmin, IsOwnerOrReadOnly, IsReviewOwnerOrReadOnly


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name']
    ordering_fields = ['name', 'created_at']
    lookup_field = 'slug'
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsStoreAdmin()]
        return super().get_permissions()


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.select_related("category").prefetch_related("images", "variants", "reviews").all()
    serializer_class = ProductSerializer
    parser_classes = [MultiPartParser, FormParser]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["name", "sku", "brand", "description"]
    ordering_fields = ["created_at", "price", "stock", "name"]
    filterset_fields = {
        'category': ['exact'],
        'category__parent': ['exact'],
        'is_active': ['exact'],
        'price': ['lte', 'gte'],
        'stock': ['gt', 'exact']
    }
    lookup_field = 'slug'

    def get_permissions(self):
        if self.action in ["list", "retrieve"]:
            return [IsAuthenticatedOrReadOnly()]
        return [IsStoreAdmin()]

    def get_queryset(self):
        queryset = super().get_queryset()
        # Filter by category slug if provided
        category_slug = self.request.query_params.get('category', None)
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)
        return queryset

    @action(detail=True, methods=["post"], permission_classes=[IsStoreAdmin], parser_classes=[MultiPartParser, FormParser])
    def add_image(self, request, slug=None):
        product = self.get_object()
        file = request.FILES.get("image")
        if not file:
            return Response({"detail": "image file required"}, status=status.HTTP_400_BAD_REQUEST)
        img = ProductImage.objects.create(
            product=product, 
            image=file, 
            sort_order=product.images.count(),
            alt_text=request.data.get('alt_text', '')
        )
        return Response(ProductImageSerializer(img).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["delete"], permission_classes=[IsStoreAdmin])
    def remove_image(self, request, slug=None):
        img_id = request.query_params.get("image_id")
        try:
            img = ProductImage.objects.get(id=img_id, product__slug=slug)
        except ProductImage.DoesNotExist:
            return Response({"detail": "Image not found"}, status=status.HTTP_404_NOT_FOUND)
        img.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ProductVariantViewSet(viewsets.ModelViewSet):
    serializer_class = ProductVariantSerializer
    permission_classes = [IsStoreAdmin]
    
    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return ProductVariant.objects.none()
        return ProductVariant.objects.filter(product__slug=self.kwargs['product_slug'])
    
    def perform_create(self, serializer):
        product_slug = self.kwargs['product_slug']
        product = Product.objects.get(slug=product_slug)
        serializer.save(product=product)


class ReviewViewSet(viewsets.ModelViewSet):
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsReviewOwnerOrReadOnly]
    
    def get_queryset(self):
        return Review.objects.filter(
            product__slug=self.kwargs['product_slug'],
            is_approved=True
        )
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context
    
    def perform_create(self, serializer):
        product_slug = self.kwargs['product_slug']
        product = Product.objects.get(slug=product_slug)
        serializer.save(user=self.request.user, product=product)
    
    @action(detail=True, methods=['post'], permission_classes=[IsStoreAdmin])
    def approve(self, request, product_slug=None, pk=None):
        review = self.get_object()
        review.is_approved = True
        review.save()
        return Response({'status': 'review approved'})


class PendingReviewViewSet(mixins.ListModelMixin,
                         mixins.RetrieveModelMixin,
                         mixins.UpdateModelMixin,
                         viewsets.GenericViewSet):
    """
    Special endpoint for store admins to manage pending reviews
    """
    serializer_class = ReviewSerializer
    permission_classes = [IsStoreAdmin]
    
    def get_queryset(self):
        return Review.objects.filter(is_approved=False)