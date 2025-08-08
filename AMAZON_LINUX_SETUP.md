# Streamlit Service Setup for Amazon Linux

## Step 1: Create a systemd service file

# Create the service file (run this on your Amazon Linux VM)
sudo tee /etc/systemd/system/log-insight-assistant.service > /dev/null << EOF
[Unit]
Description=Log Insight Assistant Streamlit App
After=network.target

[Service]
Type=simple
User=ec2-user
WorkingDirectory=/home/ec2-user/log-insight-assistant
Environment=PATH=/home/ec2-user/log-insight-assistant/venv/bin
ExecStart=/home/ec2-user/log-insight-assistant/venv/bin/streamlit run app.py --server.address 0.0.0.0 --server.port 8501 --server.headless true
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF

## Step 2: Set up Python environment (if not already done)

# Navigate to your project directory
cd /home/ec2-user/log-insight-assistant

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

## Step 3: Enable and start the service

# Reload systemd daemon
sudo systemctl daemon-reload

# Enable the service to start on boot
sudo systemctl enable log-insight-assistant.service

# Start the service
sudo systemctl start log-insight-assistant.service

# Check status
sudo systemctl status log-insight-assistant.service
