python
import json
import os
import time
import boto3

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(os.environ["TABLE_NAME"])

def handler(event, context):
    body = json.loads(event.get("body") or "{}")
    phone_number = body.get("phone_number")
    otp_input = body.get("otp")

    if not phone_number or not otp_input:
        return _response(400, {"error": "phone_number and otp are required"})

    item = table.get_item(Key={"phone_number": phone_number}).get("Item")

    if not item:
        return _response(404, {"error": "No OTP found for this number"})

    if int(item["expires_at"]) < int(time.time()):
        return _response(410, {"error": "OTP expired"})

    if item["otp"] != otp_input:
        return _response(401, {"error": "Invalid OTP"})

    table.delete_item(Key={"phone_number": phone_number})
    return _response(200, {"message": "OTP verified successfully"})

def _response(status, body):
    return {
        "statusCode": status,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body)
    }