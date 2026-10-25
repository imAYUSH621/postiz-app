#!/bin/bash
set -e

echo "[+] Creating systemd unit for Omni Creator Agent..."
cat << 'EOF' > /etc/systemd/system/omni-creator-agent.service
[Unit]
Description=Omni Autonomous Content Creator Agent Cloud Microservice
After=network.target

[Service]
Type=simple
User=ANANTMADHAV
WorkingDirectory=/opt/omni-agent
ExecStart=/opt/omni-agent/venv/bin/python -m uvicorn omni_platform.engine.omni_cloud_server:app --host 127.0.0.1 --port 7860
Restart=always
RestartSec=5
Environment=PYTHONPATH=/opt/omni-agent
Environment=FLOW_STUDIO_DIR=/opt/omni-agent/flow_studio
Environment=GOOGLE_FLOW_COOKIE_PATH=/opt/omni-agent/.google_flow_cookies.json
MemoryMax=512M

[Install]
WantedBy=multi-user.target
EOF

echo "[+] Reloading systemd and enabling service..."
systemctl daemon-reload
systemctl enable omni-creator-agent
systemctl restart omni-creator-agent
sleep 2
systemctl status omni-creator-agent --no-pager

echo "[+] Updating Nginx configuration with /omni-agent/ proxy..."
# Check if /omni-agent/ is already in nginx config
if ! grep -q "location /omni-agent/" /etc/nginx/sites-available/omnistu; then
    # Add proxy block right before the last closing brace
    sed -i '/location \/workflow-n8n\//i \    # Embedded Omni Creator Studio & API\n    location /omni-agent/ {\n        proxy_pass http://127.0.0.1:7860/;\n        proxy_http_version 1.1;\n        proxy_set_header Upgrade $http_upgrade;\n        proxy_set_header Connection "upgrade";\n        proxy_set_header Host $host;\n        proxy_set_header X-Real-IP $remote_addr;\n        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;\n        proxy_set_header X-Forwarded-Proto $scheme;\n        proxy_read_timeout 300s;\n        proxy_connect_timeout 300s;\n    }\n' /etc/nginx/sites-available/omnistu
fi

echo "[+] Testing Nginx config syntax..."
nginx -t

echo "[+] Reloading Nginx..."
systemctl reload nginx

echo "[+] Omni Creator Cloud Agent successfully deployed and active!"
