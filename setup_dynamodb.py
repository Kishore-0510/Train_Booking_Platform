
import boto3
from botocore.exceptions import ClientError
import config

def create_tables():
    """Create DynamoDB tables if they don't exist"""
    dynamodb = boto3.resource('dynamodb', region_name=config.AWS_REGION)
    
    tables_to_create = [
        {
            'TableName': config.DYNAMODB_USERS_TABLE,
            'KeySchema': [
                {'AttributeName': 'username', 'KeyType': 'HASH'}
            ],
            'AttributeDefinitions': [
                {'AttributeName': 'username', 'AttributeType': 'S'}
            ],
            'BillingMode': 'PAY_PER_REQUEST'
        },
        {
            'TableName': config.DYNAMODB_TRAINS_TABLE,
            'KeySchema': [
                {'AttributeName': 'train_id', 'KeyType': 'HASH'}
            ],
            'AttributeDefinitions': [
                {'AttributeName': 'train_id', 'AttributeType': 'S'}
            ],
            'BillingMode': 'PAY_PER_REQUEST'
        },
        {
            'TableName': config.DYNAMODB_BOOKINGS_TABLE,
            'KeySchema': [
                {'AttributeName': 'booking_id', 'KeyType': 'HASH'}
            ],
            'AttributeDefinitions': [
                {'AttributeName': 'booking_id', 'AttributeType': 'S'}
            ],
            'BillingMode': 'PAY_PER_REQUEST'
        }
    ]
    
    for table_config in tables_to_create:
        table_name = table_config['TableName']
        try:
            # Check if table exists
            dynamodb.meta.client.describe_table(TableName=table_name)
            print(f"✓ Table '{table_name}' already exists")
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceNotFoundException':
                # Create table
                print(f"Creating table '{table_name}'...")
                table = dynamodb.create_table(**table_config)
                table.wait_until_exists()
                print(f"✓ Table '{table_name}' created successfully")
            else:
                print(f"✗ Error checking table '{table_name}': {e}")
                raise

if __name__ == '__main__':
    print("Setting up DynamoDB tables for Train Booking System...")
    print(f"Region: {config.AWS_REGION}")
    print()
    
    try:
        create_tables()
        print()
        print("✓ All tables created successfully!")
        print()
        print("Next steps:")
        print("1. Update config.py with your SNS topic ARN")
        print("2. Run 'python app.py' to start the application")
        print("3. The app will automatically seed initial data on first run")
    except Exception as e:
        print(f"\n✗ Error: {e}")
        print("\nMake sure you have:")
        print("1. AWS credentials configured (aws configure)")
        print("2. Proper IAM permissions for DynamoDB")
