from rest_framework import serializers
from .models import Product, Category, ProductImage, ProductVariant, Review
from django.db import models


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug", "parent", "is_active", "created_at"]


class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ["id", "image", "alt_text", "is_primary", "sort_order", "uploaded_at"]
        read_only_fields = ["id", "uploaded_at"]


class ProductVariantSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductVariant
        fields = ["id", "sku", "attributes", "price", "stock", "is_active"]
        read_only_fields = ["id"]


class ReviewSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)
    user_id = serializers.PrimaryKeyRelatedField(
        source='user', 
        read_only=True,
        default=serializers.CurrentUserDefault()
    )
    
    class Meta:
        model = Review
        fields = ["id", "user", "user_id", "rating", "title", "body", "is_approved", "created_at"]
        read_only_fields = ["id", "created_at", "is_approved"]
        extra_kwargs = {
            'rating': {'min_value': 1, 'max_value': 5}
        }


class ProductSerializer(serializers.ModelSerializer):
    category = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all())
    images = ProductImageSerializer(many=True, read_only=True)
    variants = ProductVariantSerializer(many=True, required=False)
    reviews = ReviewSerializer(many=True, read_only=True)
    reviews_count = serializers.SerializerMethodField()
    average_rating = serializers.SerializerMethodField()
    
    # For base64 image uploads
    base64_images = serializers.ListField(
        child=serializers.CharField(allow_blank=False, trim_whitespace=False),
        write_only=True,
        required=False,
        help_text="List of base64-encoded images (e.g., ['data:image/jpeg;base64,/9j/4AAQSkZJRg...'])"
    )

    class Meta:
        model = Product
        fields = [
            "id", "name", "slug", "description", "category", "brand", "sku",
            "price", "currency", "stock", "is_active", "images", "base64_images",
            "variants", "reviews", "reviews_count", "average_rating",
            "created_at", "updated_at"
        ]
        read_only_fields = ["id", "slug", "created_at", "updated_at"]

    def get_reviews_count(self, obj):
        return obj.reviews.count()
    
    def get_average_rating(self, obj):
        reviews = obj.reviews.filter(is_approved=True)
        if reviews.exists():
            return round(reviews.aggregate(avg_rating=models.Avg('rating'))['avg_rating'], 1)
        return None

    def create(self, validated_data):
        base64_images = validated_data.pop('base64_images', [])
        variants_data = validated_data.pop('variants', [])
        request = self.context.get('request')
        
        # Create the product
        product = Product.objects.create(created_by=request.user, **validated_data)
        
        # Process base64 images
        for img_data in base64_images:
            ProductImage.create_from_base64(
                product=product,
                base64_string=img_data,
                is_primary=(product.images.count() == 0)  # First image is primary
            )
            
        # Create variants
        for variant_data in variants_data:
            ProductVariant.objects.create(product=product, **variant_data)
            
        return product

    def update(self, instance, validated_data):
        base64_images = validated_data.pop('base64_images', [])
        variants_data = validated_data.pop('variants', [])
        
        # Update product fields
        for attr, val in validated_data.items():
            setattr(instance, attr, val)
        instance.save()
        
        # Process new base64 images
        for img_data in base64_images:
            ProductImage.create_from_base64(
                product=instance,
                base64_string=img_data,
                sort_order=instance.images.count()
            )
            
        # Update or create variants
        if variants_data is not None:
            existing_variants = {str(variant.id): variant for variant in instance.variants.all()}
            updated_variant_ids = set()
            
            for variant_data in variants_data:
                variant_id = variant_data.get('id')
                if variant_id and str(variant_id) in existing_variants:
                    # Update existing variant
                    variant = existing_variants[str(variant_id)]
                    for attr, value in variant_data.items():
                        setattr(variant, attr, value)
                    variant.save()
                    updated_variant_ids.add(str(variant_id))
                else:
                    # Create new variant
                    ProductVariant.objects.create(product=instance, **variant_data)
            
            # Delete variants not included in the update
            for variant_id, variant in existing_variants.items():
                if variant_id not in updated_variant_ids:
                    variant.delete()
        
        return instance
