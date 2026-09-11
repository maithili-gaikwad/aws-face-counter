import boto3
import urllib.parse

rekognition = boto3.client("rekognition")

def lambda_handler(event, context):
    for record in event["Records"]:
        bucket = record["s3"]["bucket"]["name"]
        key = urllib.parse.unquote_plus(
            record["s3"]["object"]["key"],
            encoding="utf-8"
        )

        result = rekognition.detect_faces(
            Image={
                "S3Object": {
                    "Bucket": bucket,
                    "Name": key
                }
            },
            Attributes=["DEFAULT"]
        )

        face_count = len(result["FaceDetails"])
        print(f"Image: {key}")
        print(f"Number of faces detected: {face_count}")

    return {
        "statusCode": 200,
        "body": "Face detection completed"
    }
