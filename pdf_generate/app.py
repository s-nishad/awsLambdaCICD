import json
import uuid
import boto3
import os
from datetime import datetime

dynamodb = boto3.resource("dynamodb")
sqs = boto3.client("sqs")

TABLE_NAME = os.environ["TABLE_NAME"]
QUEUE_URL = os.environ["QUEUE_URL"]


def lambda_handler(event, context):

    case_id = str(uuid.uuid4())

    table = dynamodb.Table(TABLE_NAME)

    table.put_item(
        Item={
            "case_id": case_id,
            "status": "PENDING",
            "created_at": datetime.utcnow().isoformat()
        }
    )

    sqs.send_message(
        QueueUrl=QUEUE_URL,
        MessageBody=json.dumps({
            "case_id": case_id,
            "input_data": json.loads(event["body"])
        })
    )

    return {
        "statusCode": 200,
        "body": json.dumps({
            "case_id": case_id,
            "status": "PENDING"
        })
    }
