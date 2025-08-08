# Production Deployment Guide for Linux VM

## Prerequisites
- Linux VM with sudo access
- Domain name (optional, can use IP)
- Ports 80 and 443 open

## Step 1: Install Required Software
```bash
# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# Install Docker Compose
sudo apt install docker-compose -y

# Install Nginx
sudo apt install nginx -y

# Install Certbot for SSL (optional)
sudo apt install certbot python3-certbot-nginx -y
```

## Step 2: Clone and Build
```bash
# Clone your repo
git clone https://github.com/YOUR_USERNAME/log-insight-assistant.git
cd log-insight-assistant

# Build and run with Docker
docker-compose up -d
```

## Step 3: Configure Nginx
```bash
# Create Nginx configuration
sudo nano /etc/nginx/sites-available/log-insight-assistant
```

Add this configuration:
```nginx
server {
    listen 80;
    server_name your-domain.com;  # Replace with your domain or IP

    location / {
        proxy_pass http://localhost:8501;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
    }
}
```

```bash
# Enable the site
sudo ln -s /etc/nginx/sites-available/log-insight-assistant /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

## Step 4: Add SSL (Optional but Recommended)
```bash
# Get SSL certificate
sudo certbot --nginx -d your-domain.com
```

## Step 5: Set up Auto-updates
```bash
# Create update script
cat << 'EOF' > update.sh
#!/bin/bash
cd /path/to/log-insight-assistant
git pull origin main
docker-compose down
docker-compose up -d --build
EOF

chmod +x update.sh
```
