import json
import os
import random
import time
import boto3

dynamodb = boto3.resource("dynamodb")
sns = boto3.client("sns")
table = dynamodb.Table(os.environ["TABLE_NAME"])
OTP_TTL = int(os.environ.get("OTP_TTL", 300))

def handler(event, context):
    body = json.loads(event.get("body") or "{}")
    phone_number = body.get("phone_number")

    if not phone_number:
        return _response(400, {"error": "phone_number is required"})

    otp = str(random.randint(100000, 999999))
    expires_at = int(time.time()) + OTP_TTL

    table.put_item(Item={
        "phone_number": phone_number,
        "otp": otp,
        "expires_at": expires_at
    })

    sns.publish(
        PhoneNumber=phone_number,
        Message=f"Your verification code is {otp}. It expires in {OTP_TTL // 60} minutes.",
        MessageAttributes={
            "AWS.SNS.SMS.SenderID": {
                "DataType": "String",
                "StringValue": os.environ.get("SNS_SENDER_ID", "NETCORE")
            },
            "AWS.SNS.SMS.SMSType": {"DataType": "String", "StringValue": "Transactional"}
        }
    )

    return _response(200, {"message": "OTP sent successfully"})

def _response(status, body):
    return {
        "statusCode": status,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body)
    }