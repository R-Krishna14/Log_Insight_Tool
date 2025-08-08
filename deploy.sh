#!/bin/bash

# Log Insight Assistant - Quick Deployment Script
# Run this script on your Linux VM after cloning the repository

set -e

echo "🚀 Starting Log Insight Assistant deployment..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if running as root
if [[ $EUID -eq 0 ]]; then
   print_error "This script should not be run as root"
   exit 1
fi

# Update system
print_status "Updating system packages..."
sudo apt update && sudo apt upgrade -y

# Install Python and dependencies
print_status "Installing Python and dependencies..."
sudo apt install -y python3 python3-pip python3-venv git curl

# Create virtual environment
print_status "Creating Python virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install Python packages
print_status "Installing Python packages..."
pip install --upgrade pip
pip install -r requirements.txt

# Test installation
print_status "Testing installation..."
python3 -c "import streamlit; print('Streamlit version:', streamlit.__version__)"

# Get VM IP
VM_IP=$(hostname -I | awk '{print $1}')

print_status "Installation complete!"
echo ""
echo "🎉 Log Insight Assistant is ready!"
echo ""
echo "To start the application:"
echo "  1. Activate virtual environment: source venv/bin/activate"
echo "  2. Run the app: streamlit run app.py --server.address 0.0.0.0 --server.port 8501"
echo ""
echo "The app will be accessible at:"
echo "  - Local: http://localhost:8501"
echo "  - Network: http://$VM_IP:8501"
echo ""
echo "For production deployment, see DEPLOY_PRODUCTION.md"

# Optionally start the application
read -p "Would you like to start the application now? (y/n): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    print_status "Starting Log Insight Assistant..."
    streamlit run app.py --server.address 0.0.0.0 --server.port 8501
fi
