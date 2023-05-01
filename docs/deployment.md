# Deployment Guide

## Local Development

### Prerequisites
- Python 3.12+
- Docker and Docker Compose

### Quick Start

```bash
# Clone the repository
git clone https://github.com/balasivapindra/python-data-api.git
cd python-data-api

# Start all services
docker-compose up -d

# FastAPI: http://localhost:8000
# Flask:   http://localhost:5000
# Docs:    http://localhost:8000/docs
```

### Running Without Docker

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Start PostgreSQL and Redis locally, then:
uvicorn fastapi_app.main:app --reload --port 8000
```

## AWS Deployment

### Prerequisites
- AWS CLI configured
- Terraform >= 1.5.0
- Docker for building images

### Step 1: Build and Push Container Image

```bash
# Authenticate to ECR
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

# Build and push
docker build -t python-data-api .
docker tag python-data-api:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/python-data-api:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/python-data-api:latest
```

### Step 2: Deploy Infrastructure

```bash
cd infra/terraform

# Create terraform.tfvars
cat > terraform.tfvars <<EOF
vpc_id                  = "vpc-xxxxxx"
private_subnet_ids      = ["subnet-aaa", "subnet-bbb"]
public_subnet_ids       = ["subnet-ccc", "subnet-ddd"]
container_image         = "<account-id>.dkr.ecr.us-east-1.amazonaws.com/python-data-api:latest"
db_password             = "secure-password-here"
kafka_bootstrap_servers = "broker1:9092,broker2:9092"
jwt_secret_key          = "your-jwt-secret"
api_key                 = "your-api-key"
EOF

terraform init
terraform plan
terraform apply
```

### Step 3: Run Database Migrations

```bash
# Connect to the RDS instance and run:
psql -h <rds-endpoint> -U dataapi -d dataapi -f fastapi_app/db/migrations/001_initial.sql
```

## Architecture

```
Client -> API Gateway -> ALB -> ECS Fargate (FastAPI/Flask)
                                    |
                              PostgreSQL RDS
                                    |
                              Kafka Consumer
```

### ECS Task Configuration
- **CPU**: 512 units (0.5 vCPU)
- **Memory**: 1024 MiB
- **Desired count**: 2 tasks
- **Health check**: GET /health every 30s

### Scaling

Adjust `desired_count` in Terraform or configure auto-scaling:

```hcl
resource "aws_appautoscaling_target" "ecs" {
  max_capacity       = 10
  min_capacity       = 2
  resource_id        = "service/${cluster}/${service}"
  scalable_dimension = "ecs:service:DesiredCount"
  service_namespace  = "ecs"
}
```
