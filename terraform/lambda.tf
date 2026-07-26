data "archive_file" "generate_otp" {
  type        = "zip"
  source_file = "${path.module}/../lambda/generate_otp/generate_otp.py"
  output_path = "${path.module}/build/generate_otp.zip"
}

resource "aws_lambda_function" "generate_otp" {
  function_name    = "${var.project}-generate-otp"
  filename         = data.archive_file.generate_otp.output_path
  source_code_hash = data.archive_file.generate_otp.output_base64sha256
  handler          = "generate_otp.handler"
  runtime          = "python3.12"
  role             = aws_iam_role.lambda_exec.arn
  timeout          = 10

  environment {
    variables = {
      TABLE_NAME    = aws_dynamodb_table.otp_table.name
      OTP_TTL       = var.otp_ttl_seconds
      SNS_SENDER_ID = "NETCORE"
    }
  }
}

data "archive_file" "verify_otp" {
  type        = "zip"
  source_file = "${path.module}/../lambda/verify_otp/verify_otp.py"
  output_path = "${path.module}/build/verify_otp.zip"
}

resource "aws_lambda_function" "verify_otp" {
  function_name    = "${var.project}-verify-otp"
  filename         = data.archive_file.verify_otp.output_path
  source_code_hash = data.archive_file.verify_otp.output_base64sha256
  handler          = "verify_otp.handler"
  runtime          = "python3.12"
  role             = aws_iam_role.lambda_exec.arn
  timeout          = 10

  environment {
    variables = { TABLE_NAME = aws_dynamodb_table.otp_table.name }
  }
}

data "archive_file" "send_email" {
  type        = "zip"
  source_file = "${path.module}/../lambda/send_email/send_email.py"
  output_path = "${path.module}/build/send_email.zip"
}

resource "aws_lambda_function" "send_email" {
  function_name    = "${var.project}-send-email"
  filename         = data.archive_file.send_email.output_path
  source_code_hash = data.archive_file.send_email.output_base64sha256
  handler          = "send_email.handler"
  runtime          = "python3.12"
  role             = aws_iam_role.lambda_exec.arn
  timeout          = 10

  environment {
    variables = { SES_SENDER_EMAIL = "no-reply@yourdomain.com" }
  }
}