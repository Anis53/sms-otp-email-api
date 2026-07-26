python
import json
import os
import boto3

ses = boto3.client("ses")
SENDER = os.environ.get("SES_SENDER_EMAIL", "no-reply@yourdomain.com")

def handler(event, context):
    body = json.loads(event.get("body") or "{}")
    to_email = body.get("to_email")
    subject = body.get("subject", "Notification")
    message = body.get("message", "")

    if not to_email:
        return _response(400, {"error": "to_email is required"})

    ses.send_email(
        Source=SENDER,
        Destination={"ToAddresses": [to_email]},
        Message={
            "Subject": {"Data": subject},
            "Body": {"Text": {"Data": message}}
        }
    )
    return _response(200, {"message": "Email sent successfully"})

def _response(status, body):
    return {
        "statusCode": status,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body)
    }