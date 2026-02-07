# Train Booking System

A Flask-based train booking application with two deployment options: local development and AWS cloud deployment.

## Features

- User authentication (login/signup)
- Browse available trains with search and filtering
- Book train tickets with seat selection
- View booking history
- Admin panel for train management (add/edit/delete trains)
- Responsive web interface

## Project Structure

```
awscaps/
├── app.py                  # Local version (in-memory storage)
├── app_aws.py              # AWS version (DynamoDB + SNS)
├── config.py               # AWS configuration
├── setup_dynamodb.py       # Script to create DynamoDB tables
├── requirements.txt        # Python dependencies
├── templates/              # HTML templates
└── static/                 # CSS and static assets
```

## Prerequisites

- Python 3.7+
- Flask
- For AWS deployment: AWS account with DynamoDB and SNS access

## Installation

1. Clone the repository:
```bash
git clone <your-repo-url>
cd awscaps
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Running Locally

### Option 1: Local Version (In-Memory Storage)

Run the simple local version with in-memory storage (no AWS required):

```bash
python app.py
```

- Data is stored in memory and will reset when the app restarts
- Perfect for development and testing
- No AWS credentials needed
- Access at: http://127.0.0.1:5000

**Default credentials:**
- User: `user` / `user123`
- Admin: `admin` / `admin123`

### Option 2: AWS Version (Cloud Deployment)

For production deployment with AWS services:

1. **Configure AWS credentials:**
```bash
aws configure
```

2. **Update configuration:**
Edit `config.py` and set:
- `AWS_REGION` - Your AWS region (e.g., 'us-east-1')
- `SNS_TOPIC_ARN` - Your SNS topic ARN for notifications

3. **Create DynamoDB tables:**
```bash
python setup_dynamodb.py
```

4. **Run the AWS version:**
```bash
python app_aws.py
```

## Deployment to AWS EC2

1. **Provision an EC2 instance** with an IAM Role containing:
   - `AmazonDynamoDBFullAccess`
   - `AmazonSNSFullAccess`

2. **Clone the code** onto the instance

3. **Update configuration** in `config.py` if necessary

4. **Create DynamoDB tables:**
```bash
python setup_dynamodb.py
```

5. **Run the application:**
```bash
python app_aws.py
```

For production, use a WSGI server like `gunicorn`:
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app_aws:app
```

## AWS Services Used

- **Amazon DynamoDB**: NoSQL database for storing users, trains, and bookings
- **Amazon SNS**: Simple Notification Service for sending email notifications on key events (login, bookings, admin actions)

## DynamoDB Tables

The application uses three DynamoDB tables:

1. **TrainBooking_Users** - User accounts and authentication
   - Primary Key: `username`

2. **TrainBooking_Trains** - Train information
   - Primary Key: `train_id`

3. **TrainBooking_Bookings** - Booking records
   - Primary Key: `booking_id`

## Features Comparison

| Feature | app.py (Local) | app_aws.py (Cloud) |
|---------|----------------|-------------------|
| Data Storage | In-memory | DynamoDB |
| Notifications | Console logs | SNS emails |
| Persistence | No (resets on restart) | Yes (permanent) |
| AWS Required | No | Yes |
| Best For | Development/Testing | Production |

## Environment Variables

For AWS deployment, you can set these environment variables:

- `AWS_REGION` - AWS region (default: us-east-1)
- `SNS_TOPIC_ARN` - SNS topic ARN for notifications
- `DYNAMODB_USERS_TABLE` - Users table name (default: TrainBooking_Users)
- `DYNAMODB_TRAINS_TABLE` - Trains table name (default: TrainBooking_Trains)
- `DYNAMODB_BOOKINGS_TABLE` - Bookings table name (default: TrainBooking_Bookings)

## Troubleshooting

### Local Version Issues

**Problem:** Port 5000 already in use
```bash
# Use a different port
python app.py
# Then modify the port in app.py: app.run(port=5001)
```

### AWS Version Issues

**Problem:** `NoCredentialsError`
- Run `aws configure` and enter your AWS credentials

**Problem:** `ResourceNotFoundException`
- Run `python setup_dynamodb.py` to create the DynamoDB tables

**Problem:** SNS notifications not working
- Verify your SNS topic ARN in `config.py`
- Confirm email subscription to the SNS topic
- Check IAM permissions for SNS

## License

This project is for educational purposes.

## Demo Credentials

**User Account:**
- Username: `user`
- Password: `user123`

**Admin Account:**
- Username: `admin`
- Password: `admin123`

---

**Note:** Remember to change the secret key and default passwords before deploying to production!
