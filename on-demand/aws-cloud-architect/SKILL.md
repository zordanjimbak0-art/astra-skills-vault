---
name: aws-cloud-architect
description: AWS architecture with Well-Architected VPC design, CDK Python, S3 boto3, Lambda, API Gateway, IAM least-privilege, and cost optimization
tags: [aws, cdk, lambda, s3, boto3, api-gateway, iam, cloud, vpc, python]
tier: on-demand
version: 1.1.0
---

# AWS Cloud Architecture — Well-Architected & CDK Python

## Architecture Pillars & VPC Topology
- **Well-Architected Framework:** Operational Excellence, Security, Reliability, Performance Efficiency, Cost Optimization, Sustainability.
- **Multi-AZ VPC (`10.0.0.0/16`):** Minimum 2 public subnets (Internet Gateway / ALB) and 2 private subnets (NAT Gateway / App / Isolated RDS Multi-AZ).
- **Security Hardening:** Granular IAM Roles (no `*` resource wildcards, no hardcoded access keys), KMS encryption at-rest, TLS in-transit, CloudTrail, GuardDuty, WAF, and VPC Flow Logs.

## Install & Bootstrap
```bash
pip install aws-cdk-lib constructs boto3
npm install -g aws-cdk
aws configure
cdk bootstrap
```

## CDK Stack: Lambda + API Gateway + S3
```python
from aws_cdk import (
    Stack, Duration, RemovalPolicy,
    aws_lambda as _lambda,
    aws_apigateway as apigw,
    aws_s3 as s3,
    aws_iam as iam,
)
from constructs import Construct

class ApiStack(Stack):
    def __init__(self, scope: Construct, id: str, **kwargs):
        super().__init__(scope, id, **kwargs)

        bucket = s3.Bucket(
            self, "DataBucket",
            removal_policy=RemovalPolicy.RETAIN,
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            encryption=s3.BucketEncryption.S3_MANAGED,
            versioned=True,
            lifecycle_rules=[
                s3.LifecycleRule(
                    transitions=[s3.Transition(
                        storage_class=s3.StorageClass.INTELLIGENT_TIERING,
                        transition_after=Duration.days(90),
                    )]
                )
            ],
        )

        handler = _lambda.Function(
            self, "ApiHandler",
            runtime=_lambda.Runtime.PYTHON_3_12,
            handler="handler.main",
            code=_lambda.Code.from_asset("lambda"),
            timeout=Duration.seconds(30),
            memory_size=512,
            environment={"BUCKET_NAME": bucket.bucket_name},
            reserved_concurrent_executions=100,
        )

        bucket.grant_read_write(handler)

        api = apigw.RestApi(
            self, "Api",
            rest_api_name="Service API",
            deploy_options=apigw.StageOptions(
                throttling_rate_limit=100,
                throttling_burst_limit=200,
            ),
        )
        api.root.add_method("GET", apigw.LambdaIntegration(handler))
```

## boto3 — S3 Operations
```python
import json
import boto3

s3 = boto3.client("s3")

# Upload with server-side encryption
s3.put_object(
    Bucket="my-bucket",
    Key="data/file.json",
    Body=json.dumps({"ok": True}).encode(),
    ContentType="application/json",
    ServerSideEncryption="AES256",
)

# Presigned URL (temporary download access)
url = s3.generate_presigned_url(
    "get_object",
    Params={"Bucket": "my-bucket", "Key": "private/report.pdf"},
    ExpiresIn=3600,
)

# Paginate large buckets safely
paginator = s3.get_paginator("list_objects_v2")
for page in paginator.paginate(Bucket="my-bucket", Prefix="data/"):
    for obj in page.get("Contents", []):
        print(obj["Key"], obj["Size"])
```

## Lambda Handler Pattern
```python
import json
import os
import boto3

s3 = boto3.client("s3")
BUCKET = os.environ["BUCKET_NAME"]

def main(event: dict, context) -> dict:
    try:
        path = event.get("path", "/")
        method = event.get("httpMethod", "GET")
        if method == "GET" and path == "/data":
            resp = s3.get_object(Bucket=BUCKET, Key="latest.json")
            data = json.loads(resp["Body"].read())
            return {
                "statusCode": 200,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps(data),
            }
        return {"statusCode": 404, "body": json.dumps({"error": "Not found"})}
    except Exception as exc:
        return {"statusCode": 500, "body": json.dumps({"error": str(exc)})}
```

## Least-Privilege IAM & Cost Tips
- Scope IAM policies to exact ARN prefixes (e.g., `arn:aws:s3:::my-bucket/data/*`).
- Run `cdk synth` and `cfn-lint` before every deploy.
- Tune Lambda memory using AWS Lambda Power Tuning (more RAM scales vCPU proportionally).
- Use S3 Intelligent-Tiering and Compute Savings Plans / Spot for predictable savings.
- Audit security continuously with Prowler, AWS Config, and CloudWatch Alarms.
