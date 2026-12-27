#!/bin/bash

# RichGameiO Domain Setup Script for richgameio.online
echo "🌐 Setting up richgameio.online domain for RichGameiO..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

DOMAIN="richgameio.online"
WWW_DOMAIN="www.richgameio.online"

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check if running as root
if [[ $EUID -eq 0 ]]; then
   echo -e "${RED}❌ This script should not be run as root${NC}"
   echo "Please run as a regular user with sudo privileges"
   exit 1
fi

echo -e "${BLUE}📋 Checking prerequisites...${NC}"

# Check if nginx is installed
if ! command_exists nginx; then
    echo -e "${YELLOW}📦 Installing Nginx...${NC}"
    sudo apt update
    sudo apt install nginx -y
fi

# Check if certbot is installed
if ! command_exists certbot; then
    echo -e "${YELLOW}📦 Installing Certbot...${NC}"
    sudo apt update
    sudo apt install certbot python3-certbot-nginx -y
fi

# Check if docker is installed
if ! command_exists docker; then
    echo -e "${RED}❌ Docker is required but not installed${NC}"
    echo "Please install Docker first: https://docs.docker.com/get-docker/"
    exit 1
fi

echo -e "${GREEN}✅ All prerequisites found${NC}"

# Create production environment file
echo -e "${BLUE}🔧 Creating production environment configuration...${NC}"
cat > .env.production << EOF
# RichGameiO Production Configuration for richgameio.online

# Application Settings
DEBUG=false
SECRET_KEY=$(openssl rand -base64 32)
HOST=0.0.0.0
PORT=8000
LOG_LEVEL=WARNING

# Domain Configuration
DOMAIN=richgameio.online
DOMAIN_WITH_WWW=www.richgameio.online

# Database Connections (Update with your actual credentials)
DATABASE_URL=postgresql://richgameio:$(openssl rand -base64 16)@postgres:5432/richgameio
MONGODB_URL=mongodb://richgameio:$(openssl rand -base64 16)@mongodb:27017
MONGODB_DATABASE=richgameio
REDIS_URL=redis://:$(openssl rand -base64 16)@redis:6379

# TON Blockchain
TON_NETWORK=mainnet
MANIFEST_URL=https://richgameio.online/api/wallet/manifest

# CORS Configuration
ALLOWED_ORIGINS=["https://richgameio.online","https://www.richgameio.online"]

# Game Configuration
STARTING_BALANCE=1000
WORLD_EVENT_INTERVAL=3600
MAX_ITEMS_PER_USER=10000
MAX_BUSINESSES_PER_USER=100

# Security
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
PASSWORD_MIN_LENGTH=12

# Rate Limiting
API_RATE_LIMIT=1000
WHITELIST_RATE_LIMIT=10
LOGIN_RATE_LIMIT=5

# External Services
EMAIL_BACKEND=smtp
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=noreply@richgameio.online
SMTP_PASSWORD=your-email-password
ANALYTICS_ENABLED=true
MONITORING_ENABLED=true

# Monitoring (Optional - configure if needed)
SENTRY_DSN=https://your-sentry-dsn@sentry.io/project-id
PROMETHEUS_ENABLED=true
GRAFANA_ENABLED=true

# Feature Flags
ENABLE_WHITELIST=true
ENABLE_TON_CONNECT=true
ENABLE_WEBSOCKET=true
ENABLE_ANALYTICS=true
ENABLE_ADMIN_PANEL=false

# Performance
WORKER_PROCESSES=4
MAX_CONNECTIONS=1000
KEEPALIVE_TIMEOUT=65

# SSL/TLS
SSL_CERT_PATH=/etc/letsencrypt/live/richgameio.online/fullchain.pem
SSL_KEY_PATH=/etc/letsencrypt/live/richgameio.online/privkey.pem
FORCE_HTTPS=true
EOF

echo -e "${GREEN}✅ Created .env.production file${NC}"

# Setup Nginx configuration
echo -e "${BLUE}🔧 Setting up Nginx configuration...${NC}"

# Copy nginx config
sudo cp infrastructure/nginx/richgameio.online.conf /etc/nginx/sites-available/richgameio.online

# Create symbolic link
sudo ln -sf /etc/nginx/sites-available/richgameio.online /etc/nginx/sites-enabled/

# Remove default site
sudo rm -f /etc/nginx/sites-enabled/default

# Test nginx configuration
if sudo nginx -t; then
    echo -e "${GREEN}✅ Nginx configuration is valid${NC}"
else
    echo -e "${RED}❌ Nginx configuration has errors${NC}"
    exit 1
fi

# Restart nginx
sudo systemctl restart nginx
sudo systemctl enable nginx

echo -e "${GREEN}✅ Nginx configured for richgameio.online${NC}"

# SSL Certificate setup
echo -e "${BLUE}🔒 Setting up SSL certificate...${NC}"

# Stop nginx temporarily for standalone mode
sudo systemctl stop nginx

# Obtain SSL certificate
echo -e "${YELLOW}📜 Obtaining SSL certificate from Let's Encrypt...${NC}"
sudo certbot certonly --standalone \
    --preferred-challenges http \
    --email admin@richgameio.online \
    --agree-tos \
    --no-eff-email \
    -d richgameio.online \
    -d www.richgameio.online

# Check if certificate was obtained
if [ -f "/etc/letsencrypt/live/richgameio.online/fullchain.pem" ]; then
    echo -e "${GREEN}✅ SSL certificate obtained successfully${NC}"
else
    echo -e "${RED}❌ Failed to obtain SSL certificate${NC}"
    echo "Please check your domain DNS settings and try again"
    exit 1
fi

# Start nginx with SSL
sudo systemctl start nginx

# Setup automatic certificate renewal
echo -e "${BLUE}🔄 Setting up automatic certificate renewal...${NC}"
(sudo crontab -l 2>/dev/null; echo "0 12 * * * /usr/bin/certbot renew --quiet --nginx") | sudo crontab -

echo -e "${GREEN}✅ SSL certificate auto-renewal configured${NC}"

# Build and start production Docker containers
echo -e "${BLUE}🐳 Building and starting production containers...${NC}"

# Build frontend
cd apps/web/frontend
npm install
npm run build
cd ../../..

# Create production static directory
sudo mkdir -p /var/www/richgameio.online
sudo cp -r apps/web/frontend/dist/* /var/www/richgameio.online/
sudo chown -R www-data:www-data /var/www/richgameio.online

# Start production containers
docker-compose -f infrastructure/docker/docker-compose.prod.yml --env-file .env.production up -d --build

echo -e "\n${GREEN}🎉 richgameio.online setup completed successfully!${NC}"

echo -e "\n${BLUE}📊 Domain Status:${NC}"
echo -e "🌐 Domain:        ${GREEN}https://richgameio.online${NC}"
echo -e "🌐 WWW Redirect:  ${GREEN}https://www.richgameio.online${NC} → https://richgameio.online"
echo -e "🔒 SSL Status:    ${GREEN}Active (Let's Encrypt)${NC}"
echo -e "🔄 Auto-renewal:  ${GREEN}Configured (daily check at 12:00)${NC}"

echo -e "\n${BLUE}🔧 Service URLs:${NC}"
echo -e "🎮 Game:          ${GREEN}https://richgameio.online${NC}"
echo -e "📝 WhiteList:     ${GREEN}https://richgameio.online/whitelist${NC}"
echo -e "📖 API Docs:      ${GREEN}https://richgameio.online/api/docs${NC}"
echo -e "🔍 ReDoc:         ${GREEN}https://richgameio.online/api/redoc${NC}"
echo -e "❤️ Health Check:  ${GREEN}https://richgameio.online/health${NC}"

echo -e "\n${BLUE}🛠️ Management Commands:${NC}"
echo -e "View logs:        ${BLUE}docker-compose -f infrastructure/docker/docker-compose.prod.yml logs -f${NC}"
echo -e "Restart:          ${BLUE}docker-compose -f infrastructure/docker/docker-compose.prod.yml restart${NC}"
echo -e "Stop:             ${BLUE}docker-compose -f infrastructure/docker/docker-compose.prod.yml down${NC}"
echo -e "SSL status:       ${BLUE}sudo certbot certificates${NC}"
echo -e "Nginx status:     ${BLUE}sudo systemctl status nginx${NC}"

echo -e "\n${YELLOW}📝 Next Steps:${NC}"
echo -e "1. Update DNS records to point to this server"
echo -e "2. Test the website: https://richgameio.online"
echo -e "3. Configure monitoring and backups"
echo -e "4. Set up email service for notifications"
echo -e "5. Configure analytics and error tracking"

echo -e "\n${GREEN}🚀 Your virtual millionaire empire is now live at https://richgameio.online! 🎮💰${NC}"

