# catalog/storage.py
import mimetypes
import os
from uuid import uuid4
import boto3
from botocore.client import Config
from django.conf import settings

CONF = settings.MINIO_STORAGE

def get_s3():
    return boto3.client(
        "s3",
        endpoint_url=CONF["ENDPOINT_URL"],
        aws_access_key_id=CONF["ACCESS_KEY"],
        aws_secret_access_key=CONF["SECRET_KEY"],
        region_name=CONF.get("REGION_NAME", None),
        config=Config(s3={"addressing_style": "path"}, signature_version="s3v4"),
        verify=CONF.get("USE_SSL", False),
    )

def build_object_key(product_id: int, filename: str) -> str:
    # e.g., products/123/uuid.jpg
    name, ext = os.path.splitext(filename)
    ext = (ext or ".bin").lower()
    return f"products/{product_id}/{uuid4().hex}{ext}"

def public_object_url(key: str) -> str:
    # http://host:port/bucket/key
    base = CONF["PUBLIC_BASE_URL"].rstrip("/")
    bucket = CONF["BUCKET_NAME"]
    return f"{base}/{bucket}/{key.lstrip('/')}"

def presigned_get_url(key: str, expires_in: int = 3600) -> str:
    s3 = get_s3()
    return s3.generate_presigned_url(
        "get_object",
        Params={"Bucket": CONF["BUCKET_NAME"], "Key": key},
        ExpiresIn=expires_in,
    )

def upload_fileobj(fileobj, key: str, content_type: str | None = None):
    s3 = get_s3()
    if not content_type:
        content_type = mimetypes.guess_type(key)[0] or "application/octet-stream"
    s3.upload_fileobj(
        Fileobj=fileobj,
        Bucket=CONF["BUCKET_NAME"],
        Key=key,
        ExtraArgs={"ContentType": content_type},
    )

def image_access_url(key: str) -> str:
    return public_object_url(key) if CONF.get("PUBLIC", True) else presigned_get_url(key)

def presigned_post(key: str, content_type: str, max_size_bytes: int = 10*1024*1024, expires_in: int = 3600):
    s3 = get_s3()
    fields = {"Content-Type": content_type}
    conditions = [
        {"Content-Type": content_type},
        ["content-length-range", 0, max_size_bytes],
    ]
    return s3.generate_presigned_post(
        Bucket=CONF["BUCKET_NAME"],
        Key=key,
        Fields=fields,
        Conditions=conditions,
        ExpiresIn=expires_in,
    )
