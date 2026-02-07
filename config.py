
import os

# Development Mode - Set to False to run without AWS (uses in-memory storage)
USE_AWS = os.environ.get('USE_AWS', 'False').lower() in ('true', '1', 'yes')

# AWS Region
AWS_REGION = os.environ.get('AWS_REGION', 'us-east-1')

# DynamoDB Table Names
DYNAMODB_USERS_TABLE = os.environ.get('DYNAMODB_USERS_TABLE', 'TrainBooking_Users')
DYNAMODB_TRAINS_TABLE = os.environ.get('DYNAMODB_TRAINS_TABLE', 'TrainBooking_Trains')
DYNAMODB_BOOKINGS_TABLE = os.environ.get('DYNAMODB_BOOKINGS_TABLE', 'TrainBooking_Bookings')

# SNS Topic ARN (update this with your actual SNS topic ARN)
SNS_TOPIC_ARN = os.environ.get('SNS_TOPIC_ARN', 'arn:aws:sns:us-east-1:YOUR_ACCOUNT_ID:train-booking-notifications')

# File Upload Configuration (optional - for future train images/documents)
UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf', 'doc', 'docx'}
