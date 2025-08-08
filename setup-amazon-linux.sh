#!/bin/bash

# Complete setup script for Log Insight Assistant on Amazon Linux
# Run this script after pulling your repository

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_header() {
    echo -e "${BLUE}================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}================================${NC}"
}

# Get current user and project directory
CURRENT_USER=$(whoami)
PROJECT_DIR=$(pwd)

print_header "Setting up Log Insight Assistant on Amazon Linux"

# Step 1: Install required packages
print_status "Installing required packages..."
sudo yum update -y
sudo yum install -y python3 python3-pip git curl

# Step 2: Set up Python environment
print_status "Setting up Python virtual environment..."
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# Step 3: Test the application
print_status "Testing the application..."
python3 -c "import streamlit; print('✓ Streamlit installed successfully')"

# Step 4: Create systemd service
print_status "Creating systemd service..."
sudo tee /etc/systemd/system/log-insight-assistant.service > /dev/null << EOF
[Unit]
Description=Log Insight Assistant Streamlit App
After=network.target

[Service]
Type=simple
User=${CURRENT_USER}
WorkingDirectory=${PROJECT_DIR}
Environment=PATH=${PROJECT_DIR}/venv/bin
ExecStart=${PROJECT_DIR}/venv/bin/streamlit run app.py --server.address 0.0.0.0 --server.port 8501 --server.headless true
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF

# Step 5: Enable and start the service
print_status "Enabling and starting the service..."
sudo systemctl daemon-reload
sudo systemctl enable log-insight-assistant.service
sudo systemctl start log-insight-assistant.service

# Step 6: Configure Apache
print_status "Configuring Apache..."

# Enable required Apache modules
sudo yum install -y mod_ssl
echo "LoadModule rewrite_module modules/mod_rewrite.so" | sudo tee -a /etc/httpd/conf/httpd.conf
echo "LoadModule proxy_module modules/mod_proxy.so" | sudo tee -a /etc/httpd/conf/httpd.conf
echo "LoadModule proxy_http_module modules/mod_proxy_http.so" | sudo tee -a /etc/httpd/conf/httpd.conf
echo "LoadModule proxy_wstunnel_module modules/mod_proxy_wstunnel.so" | sudo tee -a /etc/httpd/conf/httpd.conf

# Create virtual host configuration
sudo tee /etc/httpd/conf.d/log-insight-assistant.conf > /dev/null << 'EOF'
<VirtualHost *:80>
    DocumentRoot /var/www/html
    
    # Proxy all requests to Streamlit
    ProxyPreserveHost On
    ProxyRequests Off
    
    # Main application proxy
    ProxyPass /log-insight/ http://localhost:8501/
    ProxyPassReverse /log-insight/ http://localhost:8501/
    
    # WebSocket support for Streamlit
    ProxyPass /log-insight/_stcore/stream ws://localhost:8501/_stcore/stream
    ProxyPassReverse /log-insight/_stcore/stream ws://localhost:8501/_stcore/stream
    
    # Handle WebSocket upgrade
    RewriteEngine On
    RewriteCond %{HTTP:Upgrade} websocket [NC]
    RewriteCond %{HTTP:Connection} upgrade [NC]
    RewriteRule ^/log-insight/(.*) "ws://localhost:8501/$1" [P,L]
    
    # Logging
    ErrorLog /var/log/httpd/log-insight-assistant_error.log
    CustomLog /var/log/httpd/log-insight-assistant_access.log combined
</VirtualHost>
EOF

# Step 7: Start Apache
print_status "Starting Apache..."
sudo systemctl enable httpd
sudo systemctl start httpd

# Step 8: Configure firewall (if needed)
print_status "Configuring firewall..."
# For AWS Security Groups, you need to allow HTTP (port 80) and HTTPS (port 443) in the AWS Console

# Get instance information
INSTANCE_IP=$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4 2>/dev/null || echo "Unable to get public IP")
PRIVATE_IP=$(curl -s http://169.254.169.254/latest/meta-data/local-ipv4 2>/dev/null || hostname -I | awk '{print $1}')

print_header "Setup Complete!"
echo
echo "✅ Log Insight Assistant is now running!"
echo
echo "🌐 Access URLs:"
echo "   Public IP: http://${INSTANCE_IP}/log-insight/"
echo "   Private IP: http://${PRIVATE_IP}/log-insight/"
echo
echo "📋 Service Management:"
echo "   Status: sudo systemctl status log-insight-assistant"
echo "   Restart: sudo systemctl restart log-insight-assistant"
echo "   Logs: sudo journalctl -u log-insight-assistant -f"
echo
echo "🔧 Apache Management:"
echo "   Status: sudo systemctl status httpd"
echo "   Restart: sudo systemctl restart httpd"
echo "   Logs: sudo tail -f /var/log/httpd/log-insight-assistant_access.log"
echo
print_warning "Don't forget to configure your AWS Security Group to allow HTTP (port 80) traffic!"
echo
print_status "Setup completed successfully!"
