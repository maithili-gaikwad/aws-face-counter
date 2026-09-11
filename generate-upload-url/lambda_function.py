import boto3
import json
import os
import uuid

BUCKET_NAME = "maithilibucket123"

s3 = boto3.client(
    "s3",
    region_name="ap-south-1",
    endpoint_url="https://s3.ap-south-1.amazonaws.com"
)

rekognition = boto3.client("rekognition", region_name="ap-south-1")


def lambda_handler(event, context):
    body = json.loads(event.get("body") or "{}")
    action = body.get("action", "createUploadUrl")

    if action == "countFaces":
        return count_faces(body)

    return create_upload_url(body)


def create_upload_url(body):
    file_name = os.path.basename(body.get("fileName", "image.jpg"))
    content_type = body.get("contentType", "image/jpeg")

    if not content_type.startswith("image/"):
        return response(400, {"message": "Only image files are allowed."})

    object_key = f"uploads/{uuid.uuid4()}-{file_name}"

    upload_url = s3.generate_presigned_url(
        "put_object",
        Params={
            "Bucket": BUCKET_NAME,
            "Key": object_key,
            "ContentType": content_type
        },
        ExpiresIn=300
    )

    return response(200, {"uploadUrl": upload_url, "key": object_key})


def count_faces(body):
    object_key = body.get("key", "")

    if not object_key.startswith("uploads/"):
        return response(400, {"message": "Invalid image location."})

    result = rekognition.detect_faces(
        Image={
            "S3Object": {
                "Bucket": BUCKET_NAME,
                "Name": object_key
            }
        },
        Attributes=["DEFAULT"]
    )

    return response(200, {"faceCount": len(result["FaceDetails"])})


def response(status_code, data):
    return {
        "statusCode": status_code,
        "body": json.dumps(data)
    }
