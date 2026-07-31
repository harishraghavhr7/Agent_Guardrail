# Cloud Deployment Guide

This project is fully containerized and ready for cloud deployment. Below are three deployment pathways depending on your target infrastructure.

---

## Option 1: Quick Deployment on a VM (AWS EC2 / GCP / DigitalOcean)
This is the simplest way to get both the API and database running using the existing `docker-compose.yaml` file.

### Step-by-Step Instructions:
1. **Spin up a Linux VM**: Launch a Ubuntu server (e.g., AWS EC2 t3.small) and attach an Elastic IP.
2. **Install Docker & Compose**:
   ```bash
   sudo apt update
   sudo apt install -y docker.io docker-compose
   sudo systemctl enable --now docker
   ```
3. **Copy the project**: Clone your git repository or SCP the files to the VM.
4. **Deploy Containers**:
   Navigate to the project root directory and execute:
   ```bash
   docker-compose up -d --build
   ```
5. **Open Security Group/Firewall**:
   In your cloud console, edit inbound firewall rules to allow traffic on port **`8000`** (and optionally `5432` for direct DB access).
6. **Access Dashboard**:
   Open a browser to `http://<YOUR_VM_PUBLIC_IP>:8000/dashboard`.

---

## Option 2: Enterprise AWS Deployment (ECS Fargate + RDS)
For a secure, scalable production environment, deploy serverless containers (ECS Fargate) and use a managed database (RDS).

```mermaid
graph TD
    Client[Client / Agent] -->|HTTPS| ALB[Application Load Balancer]
    ALB -->|Port 8000| ECS[AWS ECS Fargate Task]
    ECS -->|Audit Logs| RDS[(AWS RDS PostgreSQL)]
    ECS -->|Fetch Rules| Policies[policies.yaml]
```

### Step 1: Deploy a Managed PostgreSQL Database (AWS RDS)
1. Create a PostgreSQL database instance in your AWS RDS Console.
2. Ensure it runs inside a DB Subnet group within your VPC.
3. Configure the Security Group to allow inbound connections on port `5432` only from the ECS task security group.
4. Copy the connection string format:
   `postgresql://<username>:<password>@<rds-endpoint>:5432/<dbname>`

### Step 2: Push the API Image to AWS ECR
1. Create a private repository in **AWS ECR** (Elastic Container Registry) named `action-guardrail`.
2. Authenticate your local Docker daemon with AWS:
   ```bash
   aws ecr get-login-password --region <region> | docker login --username AWS --password-stdin <aws-account-id>.dkr.ecr.<region>.amazonaws.com
   ```
3. Build and tag your image:
   ```bash
   docker build -t action-guardrail .
   docker tag action-guardrail:latest <aws-account-id>.dkr.ecr.<region>.amazonaws.com/action-guardrail:latest
   ```
4. Push to ECR:
   ```bash
   docker push <aws-account-id>.dkr.ecr.<region>.amazonaws.com/action-guardrail:latest
   ```

### Step 3: Create an AWS ECS Task Definition
1. Open the **Amazon ECS** Console.
2. Register a new **Task Definition** using **Fargate**:
   * **Task Size**: 0.5 vCPU / 1 GB Memory.
   * **Container Image**: `<aws-account-id>.dkr.ecr.<region>.amazonaws.com/action-guardrail:latest`
   * **Port Mappings**: Port `8000` TCP.
   * **Environment Variables**: Set `DATABASE_URL` with your RDS connection string.

### Step 4: Create ECS Cluster & Deploy the Service
1. Create an ECS Cluster.
2. Launch your task definition as a **Service** with a desired task count of 1 or more.
3. Place tasks in private subnets.
4. Configure an **Application Load Balancer (ALB)** in public subnets to forward port `80` (HTTP) / `443` (HTTPS) to target port `8000` on the container instances.

---

## Option 3: Fast Deployment on PaaS (Railway / Render)
PaaS providers automatically build your `Dockerfile` and provision managed databases with a few clicks.

### Steps for Railway:
1. Push your repository to GitHub.
2. Log into [Railway.app](https://railway.app/) and create a new project.
3. Select **Provision PostgreSQL** $\rightarrow$ Railway creates a managed database.
4. Select **Deploy from GitHub repo** $\rightarrow$ Link your repository.
5. In the API service settings:
   * **Environment variables**: Bind the database url by setting:
     `DATABASE_URL=${{Postgres.DATABASE_URL}}`
6. Click **Generate Domain** in the settings tab.
7. Railway will compile the Dockerfile, link the DB, and issue a public `https://...` address. Go to `https://<generated-domain>.up.railway.app/dashboard` to test!
