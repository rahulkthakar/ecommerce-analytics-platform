import os
import sys
from datetime import date
import boto3
from botocore.exceptions import ClientError, NoCredentialsError

# Configuration
# Replace with your actual S3 bucket name, or set the environment variable
BUCKET_NAME = os.getenv("AWS_STORAGE_BUCKET_NAME", "ecommerce-analytics-rahulthakaraws-raw")

# Local files to target and their structural S3 prefixes
DATASETS = {
    "orders": "data/orders.csv",
    "payments": "data/payments.csv",
    "ad_spend": "data/ad_spend.csv"
}

def upload_files_to_s3():
    # Initialize the S3 client using environment config/AWS CLI credentials
    s3_client = boto3.client('s3')
    
    # Get current date partition (Format: YYYY-MM-DD)
    today_str = str(date.today())
    print(f"📂 Preparing data migration payload using execution partition date: {today_str}")

    # Determine execution base folder to locate local files accurately
    base_dir = os.path.dirname(os.path.abspath(__file__)) if "__file__" in locals() else "."

    for dataset_name, filename in DATASETS.items():
        # Handle variations where files live in parent or root ingestion directories
        local_path = os.path.join(base_dir, filename)
        if not os.path.exists(local_path):
            # Check the current working directory as a secondary fallback
            local_path = filename
            if not os.path.exists(local_path):
                print(f"❌ Error: Required local file '{filename}' was not found. Execute your data generator first.")
                continue

        # Construct target S3 object destination key
        s3_key = f"raw/{dataset_name}/{today_str}/{filename}"
        
        print(f"⏳ Syncing local data stream '{filename}' to 's3://{BUCKET_NAME}/{s3_key}'...")
        
        try:
            s3_client.upload_file(local_path, BUCKET_NAME, s3_key)
            print(f"✅ Successfully transferred {dataset_name} data asset to lake storage.")
            
        except NoCredentialsError:
            print("\n❌ IAM Credential Verification Failure:")
            print("Could not locate active AWS credentials. Run 'aws configure' or populate 'AWS_ACCESS_KEY_ID' and 'AWS_SECRET_ACCESS_KEY' environment values.")
            sys.exit(1)
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code == 'NoSuchBucket':
                print(f"\n❌ Storage Bucket Error: Target location '{BUCKET_NAME}' does not exist inside this AWS account environment.")
            else:
                print(f"\n❌ AWS Cloud Connection Error: {e}")
            sys.exit(1)

if __name__ == "__main__":
    upload_files_to_s3()
