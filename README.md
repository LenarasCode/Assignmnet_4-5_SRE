Microservices-Based Application with IaC and Incident Response

This project demonstrates the integration of Infrastructure as Code (Terraform), containerized microservices (Docker), monitoring (Prometheus & Grafana), and a realistic incident response simulation followed by a postmortem analysis.

Architecture

- Frontend: Static HTML/JS served by Nginx
- API Gateway: Nginx reverse proxy routing to backend services
- Microservices: Python FastAPI
  - `auth-service` – user authentication
  - `product-service` – product catalog
  - `order-service` – order creation (depends on PostgreSQL)
  - `user-service` – user listing
  - `chat-service` – simple chat messaging
- Database: PostgreSQL 15
- Monitoring: Prometheus (metrics scraping) + Grafana (dashboard)
- Infrastructure as Code: Terraform (AWS EC2 + security group)

Prerequisites

- Docker & Docker Compose v2
- Terraform ≥ 1.2
- AWS CLI (only for real cloud deployment; local testing works without)
- Git (optional)

Quick Start (Local)

1. Clone the repository and enter the project folder containing `docker-compose.yml`.
2. Run:
   ```bash
   docker compose up -d --build
Access the services:

Frontend: http://localhost
API Gateway: http://localhost:5000
Prometheus: http://localhost:9090
Grafana: http://localhost:3000 (admin / admin)

Cloud Deployment with Terraform
Navigate to the terraform/ directory.

Edit terraform.tfvars with your AWS key name (key_name) and region if needed.
Initialize and apply:

bash
terraform init
terraform plan -out=tfplan
terraform apply tfplan
Use the output public_ip to connect via SSH and deploy the application.

Monitoring
Prometheus scrapes /metrics from each microservice.
Import a Grafana dashboard or create a new one with the query up to monitor service health.
Incident Simulation
Modify docker-compose.yml: change order-service environment DB_HOST from db to dbb.
Restart the service:

bash
docker compose stop order-service
docker compose up -d --build order-service
Observe errors in Grafana, frontend, and container logs.

Revert DB_HOST=db and restart to restore functionality.
Documentation
docs/Incident_Report.md – full incident response report

docs/Postmortem.md – postmortem analysis
docs/Terraform.md – Infrastructure as Code explanation

Screenshots are included in the final PDF submission.
Authors
[Your Name] – 2026
(Assignment 4 + Assignment 5)
1. Assignment 4 – Incident Response Simulation
Incident Report
Incident Summary
On 29 April 2026, at 13:15 UTC, the Order Service became unable to process orders due to a database connection failure. Users attempting to place orders received HTTP 500 errors. The root cause was an incorrect DB_HOST environment variable (dbb instead of db) introduced by a manual configuration change.

Impact Assessment
Affected Service: Order Service and the frontend order placement flow.
User Impact: 100% of order creation requests failed. Other services remained functional.
Duration: Approximately 30 minutes.
Data Loss: None.

Severity Classification
P2 (High) – core transactional functionality unavailable, but no data corruption and partial system operability.

Timeline (UTC)
Time	Event
13:10	Changed DB_HOST from db to dbb in docker-compose.yml
13:11	Restarted order-service
13:12	Health check returned 503
13:15	Engineer noticed red indicator on Grafana dashboard
13:16	Logs examined: could not translate host name "dbb"
13:18	Root cause identified
13:20	Corrected DB_HOST back to db
13:22	Restarted order-service
13:23	Health check passed; test order successful
13:25	Grafana showed UP status; incident resolved
Root Cause Analysis
Direct cause: Typo in DB_HOST (dbb instead of db).

Contributing factors: No peer review on configuration changes, no automated pre‑deployment database connectivity test, no active alerting configured.

Mitigation Steps
Corrected DB_HOST=db in docker-compose.yml.
Rebuilt and restarted order-service container.
Verified service health and functional test order.

Resolution Confirmation
Health endpoint returned {"status":"ok"} (HTTP 200).

Test order created successfully.
Grafana dashboard confirmed order-service UP.
Frontend "Place Order" button worked without errors.

Postmortem Analysis
Postmortem Analysis
Incident Overview
A misconfiguration in the Order Service's database connection string led to a complete outage of order placement for approximately 30 minutes.

Customer Impact
Users were unable to place orders during the incident. All other services remained operational.

Root Cause Analysis (5 Whys)
Why did orders fail? – Order Service could not connect to the database.

Why could it not connect? – The hostname dbb does not exist.
Why was dbb used? – A typo during manual editing of docker-compose.yml.
Why was the typo not caught? – No configuration validation or peer review.
Why was detection delayed? – No active alerts were set up; reliance on manual dashboard inspection.

Detection and Response Evaluation
Detection: Grafana dashboard showed the service DOWN within 3 minutes, but without alerting it was noticed only when an engineer checked the dashboard.

Response: Root cause was identified quickly via container logs. The fix was simple, but required manual intervention on the Docker host.

Resolution Summary
The typo was corrected and the service was restarted. Health checks and functional tests confirmed full recovery.

Lessons Learned
Even trivial typos can cause critical outages.
Automated alerts are essential; visual dashboards are not sufficient.
A startup health check that validates database connectivity could prevent the container from accepting traffic.
Configuration changes must be reviewed.

Action Items
Action Item	Owner	Priority	Due Date
1	Configure Prometheus Alertmanager for service DOWN alerts	DevOps	High	2026-05-10
2	Add database ping check on Order Service startup	Backend	High	2026-05-05
3	Enforce code review for docker-compose.yml changes	Tech Lead	Medium	2026-05-01
4	Create runbook for database connectivity failures	SRE	Medium	2026-05-10
5	Implement CI stage with full stack deployment and smoke tests	DevOps	Low	2026-05-20

2. Assignment 5 – Terraform Implementation
Infrastructure as Code (Terraform)
Objective
Provision a cloud VM with required network access using Terraform in a declarative manner.

Configuration Files
main.tf – defines AWS provider and resources (EC2 instance, security group).
variables.tf – input variables (region, AMI ID, instance type, key name).
outputs.tf – public IP and DNS outputs.
terraform.tfvars – variable values.

Terraform Commands Executed
bash
cd terraform
export AWS_ACCESS_KEY_ID="fake"
export AWS_SECRET_ACCESS_KEY="fake"
export AWS_DEFAULT_REGION="us-east-1"
terraform init
terraform plan -out=tfplan

Plan shows: 2 to add (aws_security_group, aws_instance)
Network Access Rules Configured
HTTP (80) – for frontend
Grafana (3000)
Prometheus (9090)
SSH (22)
Reproducibility
The entire infrastructure can be destroyed with terraform destroy and recreated identically using the same configuration files.

terminal commands

```bash
1. Start the project locally
cd /d/microservices-project/microservices-project
docker compose up -d --build

2. Check containers
docker ps

3. Test API endpoints
curl http://localhost:5000/products
curl http://localhost:5000/users
curl http://localhost:5000/orders/health
curl -X POST http://localhost:5000/orders -H "Content-Type: application/json" -d '{"product_id":1,"quantity":2}'
curl -X POST http://localhost:5000/chat/send -H "Content-Type: application/json" -d '{"sender":"User","content":"Hello"}'
curl http://localhost:5000/chat/history

4. Monitoring checks
Open http://localhost:9090/targets (all UP)
Open http://localhost:3000 (admin/admin) – create dashboard with query "up"

5. Incident simulation
Edit docker-compose.yml: change DB_HOST from db to dbb
docker compose stop order-service
docker compose up -d --build order-service
Check errors
curl http://localhost:5000/orders/health          # 503
curl -X POST http://localhost:5000/orders ...     # 500
docker logs microservices-project-order-service-1  # error message "could not translate host name "dbb""

Optional: to force red indicator in Grafana, temporarily stop order-service
docker compose stop order-service
docker compose start order-service

6. Mitigation
Revert DB_HOST to db in docker-compose.yml
docker compose stop order-service
docker compose up -d --build order-service

7. Verification after fix
curl http://localhost:5000/orders/health          
curl -X POST http://localhost:5000/orders ...     
docker ps                                          

8. Terraform (inside terraform/ folder)
cd terraform
export AWS_ACCESS_KEY_ID="fake"
export AWS_SECRET_ACCESS_KEY="fake"
export AWS_DEFAULT_REGION="us-east-1"
terraform init
terraform plan -out=tfplan
