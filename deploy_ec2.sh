#!/usr/bin/env bash

# Exit immediately if any command exits with a non-zero status
set -e

echo "========================================================"
echo "🚀 Action Guardrail - AWS EC2 Deployment Setup Script"
echo "========================================================"

# Check if OS is Debian/Ubuntu based
if [ -f /etc/debian_version ]; then
    echo "Detected Debian/Ubuntu system. Proceeding..."
else
    echo "❌ This setup script is optimized for Debian/Ubuntu systems (e.g., standard AWS EC2 Ubuntu AMI)."
    echo "Please install Docker and Docker Compose manually on your system."
    exit 1
fi

# 1. Update package list and install prerequisites
echo "🔄 Updating packages and installing prerequisites..."
sudo apt-get update -y
sudo apt-get install -y curl git apt-transport-https ca-certificates gnupg lsb-release

# 2. Install Docker CE if not installed
if ! command -v docker &> /dev/null; then
    echo "🐳 Docker not found. Installing Docker CE..."
    # Add Docker's official GPG key
    sudo mkdir -p /etc/apt/keyrings
    curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
    
    # Set up the repository
    echo \
      "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
      $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
      
    sudo apt-get update -y
    sudo apt-get install -y docker-ce docker-ce-cli containerd.io
    
    # Enable and start Docker service
    sudo systemctl enable --now docker
    echo "✅ Docker installed successfully!"
else
    echo "✅ Docker is already installed."
fi

# 3. Install Docker Compose if not installed
if ! command -v docker-compose &> /dev/null; then
    echo "🐳 Docker Compose not found. Installing Docker Compose..."
    sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    sudo chmod +x /usr/local/bin/docker-compose
    echo "✅ Docker Compose installed successfully!"
else
    echo "✅ Docker Compose is already installed."
fi

# 4. Add current user to docker group to run without sudo (optional but recommended)
if ! groups $USER | grep &>/dev/null '\bdocker\b'; then
    echo "👤 Adding current user to the docker group..."
    sudo usermod -aG docker $USER
    echo "⚠️  Note: You might need to log out and log back in (or run 'newgrp docker') for docker group permissions to apply."
fi

# 5. Initialize environment variables
if [ ! -f .env ]; then
    echo "📄 Creating .env file from template..."
    cp .env.example .env
    
    # Generate a random password to secure the PostgreSQL container database
    SECURE_PASS=$(openssl rand -hex 16)
    
    # Update password in .env and docker-compose.yaml
    sed -i "s/postgresql:\/\/guardrail:HARISHr%402006@postgres:5432\/guardrail/postgresql:\/\/guardrail:${SECURE_PASS}@postgres:5432\/guardrail/g" docker-compose.yaml || true
    sed -i "s/POSTGRES_PASSWORD: HARISHr@2006/POSTGRES_PASSWORD: ${SECURE_PASS}/g" docker-compose.yaml || true
    
    echo "🔒 Generated a unique random database password and updated docker-compose.yaml."
    echo "⚠️  Please edit the .env file to set your GROQ_API_KEY if you plan to run the LLM Agent."
else
    echo "✅ .env file already exists. Skipping creation."
fi

# 6. Deploy system using Docker Compose
echo "🏗️ Building and launching Docker Compose containers..."
# Run docker compose using sudo if group permissions are not yet active in current session
if docker ps &> /dev/null; then
    docker-compose up -d --build
else
    sudo docker-compose up -d --build
fi

echo "========================================================"
echo "🎉 Action Guardrail deployed successfully!"
echo "========================================================"
echo "Endpoints:"
echo " - Health check: http://<YOUR_EC2_PUBLIC_IP>:8000/health"
echo " - UI Dashboard: http://<YOUR_EC2_PUBLIC_IP>:8000/dashboard"
echo ""
echo "Troubleshooting:"
echo " - Check logs:  docker-compose logs -f"
echo " - Stop server: docker-compose down"
echo "========================================================"
