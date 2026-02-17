import os
import json
import boto3

dynamodb = boto3.resource("dynamodb")
s3 = boto3.client("s3")


TABLE_NAME = os.environ["TABLE_NAME"]
BUCKET_NAME = os.environ.get("BUCKET_NAME")

def lambda_handler(event, context):

    try:
        job_id = event["pathParameters"]["job_id"]

        table = dynamodb.Table(TABLE_NAME)

        response = table.get_item(
            Key={"job_id": job_id}
        )

        if "Item" not in response:
            return {
                "statusCode": 404,
                "body": json.dumps({"error": "Job not found"})
            }

        item = response["Item"]

        result = {
            "job_id": item["job_id"],
            "status": item["status"]
        }

        if item["status"] == "COMPLETED":

            presigned_url = s3.generate_presigned_url(
                "get_object",
                Params={
                    "Bucket": BUCKET_NAME,
                    "Key": item["s3_key"]
                },
                ExpiresIn=3600  # 1 hour
            )

            result["download_url"] = presigned_url

        if item["status"] == "FAILED":
            result["error_message"] = item.get("error_message")

        return {
            "statusCode": 200,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps(result)
        }

    except Exception as e:
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)})
        }
