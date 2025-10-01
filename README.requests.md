# API Endpoints Reference

## Base URL
All endpoints are prefixed with `/api/`

## Authentication
Include the authentication token in the request header:
```
Authorization: Token YOUR_AUTH_TOKEN
```

## Admin Endpoints

### 1. Create Product
- **Endpoint**: `POST /admin/products/`
- **Description**: Create a new product with base64 images and variants
- **Payload**:
  ```json
  {
    "name": "Premium Coir Mat",
    "description": "High-quality coir doormat",
    "category": 1,
    "brand": "CocoLuxe",
    "sku": "COIR-001",
    "price": "24.99",
    "currency": "INR",
    "stock": 100,
    "is_active": true,
    "base64_images": [
      "data:image/jpeg;base64,",
      "data:image/jpeg;base64,"
    ],
    "variants": [
      {
        "sku": "COIR-001-RED",
        "attributes": {"color": "Red", "size": "Medium"},
        "price": 24.99,
        "stock": 50,
        "is_active": true
      }
    ]
  }
  ```

### 2. Add Image to Product
- **Endpoint**: `POST /admin/products/{product_slug}/add_image/`
- **Description**: Add a new image to an existing product
- **Payload**:
  ```json
  {
    "base64_image": "data:image/jpeg;base64,",
    "alt_text": "Front view of the mat"
  }
  ```

### 3. Remove Image from Product
- **Endpoint**: `DELETE /admin/products/{product_slug}/remove_image/`
- **Query Params**: `image_id` (required)
- **Description**: Remove an image from a product

### 4. Manage Product Variants
- **List/Create Variants**: `GET/POST /admin/products/{product_slug}/variants/`
- **Retrieve/Update/Delete Variant**: `GET/PUT/DELETE /admin/products/{product_slug}/variants/{id}/`
- **Variant Payload**:
  ```json
  {
    "sku": "COIR-001-BLUE",
    "attributes": {"color": "Blue", "size": "Large"},
    "price": 29.99,
    "stock": 75,
    "is_active": true
  }
  ```

### 5. Manage Reviews (Admin)
- **List Pending Reviews**: `GET /admin/reviews/pending/`
- **Approve Review**: `POST /admin/products/{product_slug}/reviews/{id}/approve/`

## Public Endpoints

### 1. List/Retrieve Products
- **List Products**: `GET /catalog/products/`
  - **Query Params**: 
    - `category` (slug)
    - `search` (searches in name, description, brand)
    - `min_price`, `max_price`
    - `in_stock` (boolean)
    - `ordering` (price, -price, name, -name, created_at, -created_at)

- **Retrieve Product**: `GET /catalog/products/{slug}/`

### 2. Manage Reviews (Public)
- **List/Create Reviews**: `GET/POST /catalog/products/{product_slug}/reviews/`
- **Review Payload**:
  ```json
  {
    "rating": 5,
    "title": "Great Product!",
    "body": "Very comfortable and durable.",
    "base64_image": "data:image/jpeg;base64,"
  }
  ```

## Response Format
All successful responses will be in the following format:
```json
{
  "status": "success",
  "data": { ... },
  "message": "Operation completed successfully"
}
```

## Error Format
Error responses will follow this format:
```json
{
  "status": "error",
  "error": {
    "code": "error_code",
    "message": "Human-readable error message",
    "details": { ... }  // Optional additional error details
  }
}
```

## Status Codes
- `200 OK` - Request successful
- `201 Created` - Resource created successfully
- `400 Bad Request` - Invalid request data
- `401 Unauthorized` - Authentication required
- `403 Forbidden` - Insufficient permissions
- `404 Not Found` - Resource not found
- `500 Internal Server Error` - Server error
