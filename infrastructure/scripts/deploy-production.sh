#!/bin/bash

# RichGameiO Production Deployment Script for richgameio.online
echo "🚀 Deploying RichGameiO to richgameio.online..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

DOMAIN="richgameio.online"
PROJECT_DIR="/opt/richgameio"
BACKUP_DIR="/opt/richgameio-backups"

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check if running as root
if [[ $EUID -ne 0 ]]; then
   echo -e "${RED}❌ This script must be run as root for production deployment${NC}"
   echo "Usage: sudo ./infrastructure/scripts/deploy-production.sh"
   exit 1
fi

echo -e "${BLUE}📋 Starting production deployment...${NC}"

# Create project directory
if [ ! -d "$PROJECT_DIR" ]; then
    echo -e "${BLUE}📁 Creating project directory...${NC}"
    mkdir -p "$PROJECT_DIR"
fi

# Create backup directory
mkdir -p "$BACKUP_DIR"

# Backup existing deployment if it exists
if [ -d "$PROJECT_DIR/.git" ]; then
    echo -e "${YELLOW}💾 Creating backup of existing deployment...${NC}"
    BACKUP_NAME="backup-$(date +%Y%m%d-%H%M%S)"
    cp -r "$PROJECT_DIR" "$BACKUP_DIR/$BACKUP_NAME"
    echo -e "${GREEN}✅ Backup created: $BACKUP_DIR/$BACKUP_NAME${NC}"
fi

# Clone/update repository
cd "$PROJECT_DIR"
if [ -d ".git" ]; then
    echo -e "${BLUE}🔄 Updating repository...${NC}"
    git pull origin main
else
    echo -e "${BLUE}📥 Cloning repository...${NC}"
    git clone https://github.com/richgameio/richgameio.git .
fi

# Install dependencies
echo -e "${BLUE}📦 Installing dependencies...${NC}"

# Install UV if not present
if ! command_exists uv; then
    curl -LsSf https://astral.sh/uv/install.sh | sh
    source /root/.cargo/env
fi

# Install Python dependencies
uv sync --frozen

# Install Node.js dependencies and build frontend
echo -e "${BLUE}⚛️ Building frontend...${NC}"
cd apps/web/frontend
npm ci --only=production
npm run build
cd ../../..

# Copy built frontend to nginx directory
echo -e "${BLUE}📁 Deploying frontend...${NC}"
rm -rf /var/www/richgameio.online
mkdir -p /var/www/richgameio.online
cp -r apps/web/frontend/dist/* /var/www/richgameio.online/
cp -r apps/web/static/* /var/www/richgameio.online/static/
chown -R www-data:www-data /var/www/richgameio.online

# Setup environment
echo -e "${BLUE}🔧 Setting up environment...${NC}"
if [ ! -f ".env.production" ]; then
    cp config/environments/production.env .env.production
    echo -e "${YELLOW}⚠️  Please edit .env.production with your actual credentials${NC}"
fi

# Setup SSL certificate if not exists
if [ ! -f "/etc/letsencrypt/live/richgameio.online/fullchain.pem" ]; then
    echo -e "${BLUE}🔒 Setting up SSL certificate...${NC}"
    
    # Stop nginx for standalone mode
    systemctl stop nginx
    
    # Obtain certificate
    certbot certonly --standalone \
        --preferred-challenges http \
        --email admin@richgameio.online \
        --agree-tos \
        --no-eff-email \
        -d richgameio.online \
        -d www.richgameio.online
    
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✅ SSL certificate obtained${NC}"
    else
        echo -e "${RED}❌ Failed to obtain SSL certificate${NC}"
        echo "Please check domain DNS settings"
        exit 1
    fi
fi

# Setup nginx
echo -e "${BLUE}🌐 Configuring Nginx...${NC}"
cp infrastructure/nginx/richgameio.online.conf /etc/nginx/sites-available/richgameio.online
ln -sf /etc/nginx/sites-available/richgameio.online /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default

# Test nginx config
if nginx -t; then
    echo -e "${GREEN}✅ Nginx configuration is valid${NC}"
    systemctl restart nginx
    systemctl enable nginx
else
    echo -e "${RED}❌ Nginx configuration has errors${NC}"
    exit 1
fi

# Start production containers
echo -e "${BLUE}🐳 Starting production containers...${NC}"
docker-compose -f infrastructure/docker/docker-compose.prod.yml --env-file .env.production up -d --build

# Wait for services to start
echo -e "${YELLOW}⏳ Waiting for services to start...${NC}"
sleep 30

# Health checks
echo -e "${BLUE}🔍 Performing health checks...${NC}"

# Check nginx
if systemctl is-active --quiet nginx; then
    echo -e "${GREEN}✅ Nginx is running${NC}"
else
    echo -e "${RED}❌ Nginx is not running${NC}"
fi

# Check SSL certificate
if curl -s -I https://richgameio.online | grep -q "200 OK"; then
    echo -e "${GREEN}✅ HTTPS is working${NC}"
else
    echo -e "${YELLOW}⚠️  HTTPS check failed (might be DNS propagation)${NC}"
fi

# Check API
if curl -s -f http://localhost:8000/api/health >/dev/null; then
    echo -e "${GREEN}✅ Backend API is healthy${NC}"
else
    echo -e "${RED}❌ Backend API health check failed${NC}"
fi

# Check Docker containers
echo -e "\n${BLUE}📊 Container Status:${NC}"
docker-compose -f infrastructure/docker/docker-compose.prod.yml ps

# Setup monitoring
echo -e "${BLUE}📊 Setting up monitoring...${NC}"

# Setup log rotation
cat > /etc/logrotate.d/richgameio << EOF
/var/log/nginx/access.log
/var/log/nginx/error.log
/opt/richgameio/logs/*.log {
    daily
    missingok
    rotate 52
    compress
    delaycompress
    notifempty
    create 644 www-data www-data
    postrotate
        systemctl reload nginx
    endscript
}
EOF

# Setup automatic certificate renewal
(crontab -l 2>/dev/null; echo "0 12 * * * /usr/bin/certbot renew --quiet --nginx") | crontab -

# Setup automatic backup
(crontab -l 2>/dev/null; echo "0 2 * * * /opt/richgameio/infrastructure/scripts/backup.sh") | crontab -

echo -e "\n${GREEN}🎉 Production deployment completed successfully!${NC}"

echo -e "\n${BLUE}🌐 Your game is now live at:${NC}"
echo -e "🎮 Game:          ${GREEN}https://richgameio.online${NC}"
echo -e "📝 WhiteList:     ${GREEN}https://richgameio.online/whitelist${NC}"
echo -e "📖 API Docs:      ${GREEN}https://richgameio.online/api/docs${NC}"
echo -e "🔍 ReDoc:         ${GREEN}https://richgameio.online/api/redoc${NC}"
echo -e "❤️ Health:        ${GREEN}https://richgameio.online/health${NC}"

echo -e "\n${YELLOW}📝 Important Notes:${NC}"
echo -e "1. Update DNS records to point richgameio.online to this server"
echo -e "2. Edit .env.production with your actual database credentials"
echo -e "3. Configure email settings for notifications"
echo -e "4. Set up monitoring and alerting"
echo -e "5. Configure backup strategy"

echo -e "\n${BLUE}🛠️ Management Commands:${NC}"
echo -e "View logs:        ${BLUE}docker-compose -f infrastructure/docker/docker-compose.prod.yml logs -f${NC}"
echo -e "Restart:          ${BLUE}docker-compose -f infrastructure/docker/docker-compose.prod.yml restart${NC}"
echo -e "Update:           ${BLUE}./infrastructure/scripts/deploy-production.sh${NC}"
echo -e "Backup:           ${BLUE}./infrastructure/scripts/backup.sh${NC}"
echo -e "SSL status:       ${BLUE}certbot certificates${NC}"

echo -e "\n${GREEN}🚀 Welcome to the virtual millionaire empire at richgameio.online! 🎮💎${NC}"

