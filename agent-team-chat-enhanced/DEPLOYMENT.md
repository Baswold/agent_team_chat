# Deployment Guide

This guide covers deploying Agent Team Chat to production environments.

## Table of Contents
- [Prerequisites](#prerequisites)
- [Deployment Methods](#deployment-methods)
  - [Docker Deployment](#docker-deployment)
  - [Manual Deployment](#manual-deployment)
  - [Cloud Platform Deployment](#cloud-platform-deployment)
- [Reverse Proxy Setup](#reverse-proxy-setup)
- [Security Hardening](#security-hardening)
- [Monitoring and Logging](#monitoring-and-logging)
- [Backup and Recovery](#backup-and-recovery)
- [Scaling](#scaling)
- [Troubleshooting](#troubleshooting)

## Prerequisites

### System Requirements
- Python 3.11 or higher
- SQLite 3.35+ with FTS5 support
- 512MB RAM minimum (1GB+ recommended)
- 1GB disk space minimum

### Network Requirements
- Port 5001 accessible (or configured port)
- HTTPS/TLS certificate (recommended for production)
- Firewall configured to allow necessary traffic

## Deployment Methods

### Docker Deployment (Recommended)

#### Quick Start with Docker Compose

```bash
# Clone repository
git clone https://github.com/your-username/agent-team-chat-enhanced.git
cd agent-team-chat-enhanced

# Create and configure environment
cp .env.example .env
# Edit .env with your configuration

# Generate secure secret key
echo "FLASK_SECRET_KEY=$(python3 -c 'import secrets; print(secrets.token_hex(32))')" >> .env

# Start with Docker Compose
docker-compose up -d

# Check logs
docker-compose logs -f

# Access at http://your-server:5001
```

#### Production Docker Compose

```yaml
# docker-compose.prod.yml
version: '3.8'

services:
  agent-team-chat:
    build: .
    restart: always
    ports:
      - "127.0.0.1:5001:5001"  # Only expose to localhost
    environment:
      - ATC_PRODUCTION=true
      - FLASK_DEBUG=false
      - ATC_LOG_JSON=true
    volumes:
      - ./data:/app/data
      - ./images:/app/images
      - ./.env:/app/.env:ro
    healthcheck:
      test: ["CMD", "python", "-c", "import requests; requests.get('http://localhost:5001/api/health')"]
      interval: 30s
      timeout: 10s
      retries: 3

  nginx:
    image: nginx:alpine
    restart: always
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf:ro
      - ./nginx/ssl:/etc/nginx/ssl:ro
      - /etc/letsencrypt:/etc/letsencrypt:ro
    depends_on:
      - agent-team-chat
```

### Manual Deployment

#### 1. Server Setup

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install dependencies
sudo apt install -y python3.11 python3.11-venv python3-pip sqlite3 nginx

# Create application user
sudo useradd -r -s /bin/bash -d /opt/agent-team-chat atc
```

#### 2. Install Application

```bash
# Switch to app user
sudo su - atc

# Clone repository
git clone https://github.com/your-username/agent-team-chat-enhanced.git
cd agent-team-chat-enhanced

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install application
pip install --upgrade pip
pip install -e .
pip install -r requirements.txt
```

#### 3. Configure Application

```bash
# Create .env file
cp .env.example .env

# Edit configuration
nano .env
```

Set the following in `.env`:
```bash
ATC_DB_PATH=/opt/agent-team-chat/data/data.db
ATC_IMAGE_DIR=/opt/agent-team-chat/images
FLASK_SECRET_KEY=<generate-secure-key>
FLASK_DEBUG=false
ATC_PRODUCTION=true
ATC_LOG_JSON=true
```

#### 4. Create Systemd Service

```bash
# Exit atc user
exit

# Create systemd service
sudo nano /etc/systemd/system/agent-team-chat.service
```

Add the following:
```ini
[Unit]
Description=Agent Team Chat Web Service
After=network.target

[Service]
Type=simple
User=atc
Group=atc
WorkingDirectory=/opt/agent-team-chat/agent-team-chat-enhanced
Environment="PATH=/opt/agent-team-chat/agent-team-chat-enhanced/venv/bin"
EnvironmentFile=/opt/agent-team-chat/agent-team-chat-enhanced/.env
ExecStart=/opt/agent-team-chat/agent-team-chat-enhanced/venv/bin/python -m agent_team_chat.frontend
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

#### 5. Start Service

```bash
# Reload systemd
sudo systemctl daemon-reload

# Enable service
sudo systemctl enable agent-team-chat

# Start service
sudo systemctl start agent-team-chat

# Check status
sudo systemctl status agent-team-chat

# View logs
sudo journalctl -u agent-team-chat -f
```

### Cloud Platform Deployment

#### AWS EC2

```bash
# Launch EC2 instance (t3.micro or larger)
# Amazon Linux 2 or Ubuntu 22.04

# SSH into instance
ssh -i your-key.pem ec2-user@your-instance-ip

# Follow manual deployment steps above

# Configure security group
# - Allow SSH (22) from your IP
# - Allow HTTP (80) from anywhere
# - Allow HTTPS (443) from anywhere
# - Allow 5001 from localhost only
```

#### Google Cloud Run

```bash
# Build and push image
gcloud builds submit --tag gcr.io/YOUR-PROJECT/agent-team-chat

# Deploy to Cloud Run
gcloud run deploy agent-team-chat \
  --image gcr.io/YOUR-PROJECT/agent-team-chat \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars FLASK_PORT=8080
```

#### Heroku

```bash
# Create Heroku app
heroku create your-app-name

# Set buildpack
heroku buildpacks:set heroku/python

# Set environment variables
heroku config:set FLASK_SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(32))")
heroku config:set FLASK_PORT=8080
heroku config:set ATC_PRODUCTION=true

# Deploy
git push heroku main
```

## Reverse Proxy Setup

### Nginx Configuration

Create `/etc/nginx/sites-available/agent-team-chat`:

```nginx
# HTTP - redirect to HTTPS
server {
    listen 80;
    listen [::]:80;
    server_name your-domain.com;
    return 301 https://$server_name$request_uri;
}

# HTTPS
server {
    listen 443 ssl http2;
    listen [::]:443 ssl http2;
    server_name your-domain.com;

    # SSL Configuration
    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;

    # Security Headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;

    # Logging
    access_log /var/log/nginx/agent-team-chat-access.log;
    error_log /var/log/nginx/agent-team-chat-error.log;

    # Proxy settings
    location / {
        proxy_pass http://127.0.0.1:5001;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;

        # WebSocket support
        proxy_buffering off;
    }

    # Static files caching
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot)$ {
        proxy_pass http://127.0.0.1:5001;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    # API endpoints - no caching
    location /api/ {
        proxy_pass http://127.0.0.1:5001;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        add_header Cache-Control "no-store, no-cache, must-revalidate";
    }

    # Client max body size
    client_max_body_size 10M;
}
```

Enable and restart:
```bash
sudo ln -s /etc/nginx/sites-available/agent-team-chat /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### Apache Configuration

```apache
<VirtualHost *:443>
    ServerName your-domain.com

    SSLEngine on
    SSLCertificateFile /etc/letsencrypt/live/your-domain.com/fullchain.pem
    SSLCertificateKeyFile /etc/letsencrypt/live/your-domain.com/privkey.pem

    ProxyPreserveHost On
    ProxyPass / http://127.0.0.1:5001/
    ProxyPassReverse / http://127.0.0.1:5001/

    # WebSocket support
    RewriteEngine On
    RewriteCond %{HTTP:Upgrade} =websocket [NC]
    RewriteRule /(.*)           ws://127.0.0.1:5001/$1 [P,L]
</VirtualHost>
```

## Security Hardening

### 1. Generate Strong Secrets

```bash
# Generate Flask secret key
python3 -c "import secrets; print(secrets.token_hex(32))"

# Add to .env
FLASK_SECRET_KEY=<generated-key>
```

### 2. Configure Firewall (UFW)

```bash
# Allow SSH
sudo ufw allow 22/tcp

# Allow HTTP and HTTPS
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# Enable firewall
sudo ufw enable
```

### 3. Set File Permissions

```bash
# Set database permissions
chmod 600 /opt/agent-team-chat/data/data.db
chown atc:atc /opt/agent-team-chat/data/data.db

# Set .env permissions
chmod 600 /opt/agent-team-chat/agent-team-chat-enhanced/.env
chown atc:atc /opt/agent-team-chat/agent-team-chat-enhanced/.env
```

### 4. Disable Debug Mode

```bash
# In .env
FLASK_DEBUG=false
ATC_DEV_MODE=false
ATC_PRODUCTION=true
```

### 5. Configure Rate Limiting

```bash
# In .env - adjust based on your needs
ATC_RATE_LIMIT_CAPACITY=5
ATC_RATE_LIMIT_INTERVAL=60
ATC_GLOBAL_RATE_LIMIT=60
```

## Monitoring and Logging

### Structured Logging

```bash
# Enable JSON logging for log aggregation
ATC_LOG_JSON=true
ATC_LOG_LEVEL=INFO
```

### Log Rotation

Create `/etc/logrotate.d/agent-team-chat`:
```
/var/log/agent-team-chat/*.log {
    daily
    rotate 14
    compress
    delaycompress
    notifempty
    create 0640 atc atc
    sharedscripts
    postrotate
        systemctl reload agent-team-chat
    endscript
}
```

### Health Monitoring

```bash
# Check health endpoint
curl http://localhost:5001/api/health

# Expected response:
{
  "success": true,
  "status": "healthy",
  "database": "connected",
  "projects_count": 5
}
```

### Uptime Monitoring

Use external services like:
- UptimeRobot
- Pingdom
- StatusCake

Configure to check: `https://your-domain.com/api/health`

## Backup and Recovery

### Database Backup

```bash
#!/bin/bash
# /opt/agent-team-chat/backup.sh

BACKUP_DIR="/opt/agent-team-chat/backups"
DB_PATH="/opt/agent-team-chat/data/data.db"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

# Create backup directory
mkdir -p $BACKUP_DIR

# Backup database
sqlite3 $DB_PATH ".backup '$BACKUP_DIR/data_$TIMESTAMP.db'"

# Compress
gzip $BACKUP_DIR/data_$TIMESTAMP.db

# Delete backups older than 30 days
find $BACKUP_DIR -name "data_*.db.gz" -mtime +30 -delete

echo "Backup completed: data_$TIMESTAMP.db.gz"
```

Make executable and add to cron:
```bash
chmod +x /opt/agent-team-chat/backup.sh

# Add to crontab (daily at 2 AM)
0 2 * * * /opt/agent-team-chat/backup.sh >> /var/log/agent-team-chat/backup.log 2>&1
```

### Restore from Backup

```bash
# Stop service
sudo systemctl stop agent-team-chat

# Restore database
gunzip -c /opt/agent-team-chat/backups/data_20250113_020000.db.gz > /opt/agent-team-chat/data/data.db

# Set permissions
chown atc:atc /opt/agent-team-chat/data/data.db
chmod 600 /opt/agent-team-chat/data/data.db

# Start service
sudo systemctl start agent-team-chat
```

## Scaling

### Horizontal Scaling

Agent Team Chat uses SQLite, which doesn't support horizontal scaling. For high-traffic deployments:

1. **Option 1**: Use multiple instances with separate databases (shard by project)
2. **Option 2**: Migrate to PostgreSQL (requires code modifications)
3. **Option 3**: Use read replicas for search/query operations

### Vertical Scaling

Increase resources based on load:
- **Low traffic** (<100 users): 1 CPU, 512MB RAM
- **Medium traffic** (100-1000 users): 2 CPU, 2GB RAM
- **High traffic** (1000+ users): 4+ CPU, 4GB+ RAM

### Database Optimization

```sql
-- Run periodically
VACUUM;
ANALYZE;
PRAGMA optimize;
```

Add to cron:
```bash
# Weekly optimization (Sunday 3 AM)
0 3 * * 0 sqlite3 /opt/agent-team-chat/data/data.db "VACUUM; ANALYZE; PRAGMA optimize;" >> /var/log/agent-team-chat/optimize.log 2>&1
```

## Troubleshooting

### Service Won't Start

```bash
# Check logs
sudo journalctl -u agent-team-chat -n 50

# Common issues:
# 1. Port already in use
sudo lsof -i :5001

# 2. Database locked
sudo fuser /opt/agent-team-chat/data/data.db

# 3. Permission errors
sudo chown -R atc:atc /opt/agent-team-chat
```

### High CPU Usage

```bash
# Check process
top -u atc

# Check database size
du -sh /opt/agent-team-chat/data/

# Vacuum database
sqlite3 /opt/agent-team-chat/data/data.db "VACUUM;"
```

### Database Corruption

```bash
# Check integrity
sqlite3 /opt/agent-team-chat/data/data.db "PRAGMA integrity_check;"

# If corrupted, restore from backup
# See "Restore from Backup" section
```

### WebSocket Issues

```bash
# Check nginx WebSocket proxy
curl -i -N -H "Connection: Upgrade" -H "Upgrade: websocket" http://localhost:5001

# Ensure nginx has WebSocket support
nginx -V 2>&1 | grep -o with-http_realip_module
```

## Support

For additional help:
- GitHub Issues: https://github.com/your-username/agent-team-chat-enhanced/issues
- Documentation: https://github.com/your-username/agent-team-chat-enhanced#readme
- Security Issues: See SECURITY.md

---

*Last updated: January 2025*
