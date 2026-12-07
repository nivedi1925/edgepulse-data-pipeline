#TODO:
#   Connect to minio server and enable lifecycle management.
# 
# 
import boto3
from dotenv import load_dotenv
import os

# Load minio IP
load_dotenv('./.env')
ip = os.getenv("IP")
port = os.getenv("PORT")
minio_user = os.getenv("MINIO_ROOT_USER")
minio_password = os.getenv("MINIO_ROOT_PASSWORD")


# Connect to Boto3

s3 = boto3.client(
    service_name = 's3',
    endpoint_url = "http://" + ip + ":" + port,
    aws_access_key_id = minio_user,
    aws_secret_access_key = minio_password
)

response = s3.put_bucket_lifecycle_configuration(
    Bucket = 'bronze',
    LifecycleConfiguration={
        "Rules": [
            {
                "ID": "expire-bronze-after-1-days",
                "Status": "Enabled",
                "Filter": {"Prefix": ""},
                "Expiration": {"Days": 1},
            }
        ]
    },
)
print(s3.get_bucket_lifecycle_configuration(Bucket="bronze")["Rules"])
# print(response)