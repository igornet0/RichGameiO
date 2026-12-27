#!/bin/bash

# RichGameiO Production Backup Script for richgameio.online
echo "💾 Creating backup for richgameio.online..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

BACKUP_DIR="/opt/richgameio-backups"
TIMESTAMP=$(date +%Y%m%d-%H%M%S)
BACKUP_NAME="richgameio-backup-$TIMESTAMP"
BACKUP_PATH="$BACKUP_DIR/$BACKUP_NAME"

# Create backup directory
mkdir -p "$BACKUP_PATH"

echo -e "${BLUE}📁 Creating backup: $BACKUP_NAME${NC}"

# Backup PostgreSQL
echo -e "${BLUE}🐘 Backing up PostgreSQL...${NC}"
docker-compose -f infrastructure/docker/docker-compose.prod.yml exec -T postgres pg_dump -U richgameio richgameio > "$BACKUP_PATH/postgres.sql"

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ PostgreSQL backup completed${NC}"
else
    echo -e "${RED}❌ PostgreSQL backup failed${NC}"
fi

# Backup MongoDB
echo -e "${BLUE}🍃 Backing up MongoDB...${NC}"
docker-compose -f infrastructure/docker/docker-compose.prod.yml exec mongodb mongodump --username richgameio --password richgameio_password --out /tmp/backup
docker cp richgameio_mongodb_prod:/tmp/backup "$BACKUP_PATH/mongodb"

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ MongoDB backup completed${NC}"
else
    echo -e "${RED}❌ MongoDB backup failed${NC}"
fi

# Backup Redis
echo -e "${BLUE}🔴 Backing up Redis...${NC}"
docker-compose -f infrastructure/docker/docker-compose.prod.yml exec redis redis-cli --rdb /tmp/dump.rdb
docker cp richgameio_redis_prod:/tmp/dump.rdb "$BACKUP_PATH/redis.rdb"

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Redis backup completed${NC}"
else
    echo -e "${RED}❌ Redis backup failed${NC}"
fi

# Backup application files
echo -e "${BLUE}📄 Backing up application files...${NC}"
cp -r apps/ "$BACKUP_PATH/"
cp -r core/ "$BACKUP_PATH/"
cp -r infrastructure/ "$BACKUP_PATH/"
cp -r config/ "$BACKUP_PATH/"
cp .env.production "$BACKUP_PATH/" 2>/dev/null || true
cp pyproject.toml "$BACKUP_PATH/"
cp README.md "$BACKUP_PATH/"

# Backup Nginx configuration
echo -e "${BLUE}🌐 Backing up Nginx configuration...${NC}"
mkdir -p "$BACKUP_PATH/nginx"
cp /etc/nginx/sites-available/richgameio.online "$BACKUP_PATH/nginx/"
cp -r /etc/letsencrypt/live/richgameio.online "$BACKUP_PATH/nginx/ssl" 2>/dev/null || true

# Backup static files
echo -e "${BLUE}📁 Backing up static files...${NC}"
cp -r /var/www/richgameio.online "$BACKUP_PATH/www"

# Create backup info file
echo -e "${BLUE}📝 Creating backup info...${NC}"
cat > "$BACKUP_PATH/backup-info.txt" << EOF
RichGameiO Backup Information
============================

Backup Name: $BACKUP_NAME
Created: $(date)
Domain: richgameio.online
Server: $(hostname)
Server IP: $(curl -s ifconfig.me)

Contents:
- PostgreSQL database dump (postgres.sql)
- MongoDB collections (mongodb/)
- Redis data (redis.rdb)
- Application source code (apps/, core/, infrastructure/, config/)
- Nginx configuration (nginx/)
- Static files (www/)
- Environment configuration (.env.production)

Restore Command:
./infrastructure/scripts/restore.sh $BACKUP_NAME

Notes:
- Backup size: $(du -sh "$BACKUP_PATH" | cut -f1)
- Docker containers were running during backup
- SSL certificates included (if accessible)
EOF

# Compress backup
echo -e "${BLUE}🗜️ Compressing backup...${NC}"
cd "$BACKUP_DIR"
tar -czf "$BACKUP_NAME.tar.gz" "$BACKUP_NAME"
rm -rf "$BACKUP_NAME"

# Calculate backup size
BACKUP_SIZE=$(du -sh "$BACKUP_NAME.tar.gz" | cut -f1)

echo -e "${GREEN}✅ Backup completed successfully!${NC}"
echo -e "\n${BLUE}📊 Backup Details:${NC}"
echo -e "Name:     ${GREEN}$BACKUP_NAME${NC}"
echo -e "Size:     ${GREEN}$BACKUP_SIZE${NC}"
echo -e "Location: ${GREEN}$BACKUP_DIR/$BACKUP_NAME.tar.gz${NC}"

# Cleanup old backups (keep last 7 days)
echo -e "${BLUE}🧹 Cleaning up old backups...${NC}"
find "$BACKUP_DIR" -name "richgameio-backup-*.tar.gz" -mtime +7 -delete

REMAINING_BACKUPS=$(find "$BACKUP_DIR" -name "richgameio-backup-*.tar.gz" | wc -l)
echo -e "${GREEN}✅ Cleanup completed. Remaining backups: $REMAINING_BACKUPS${NC}"

# Optional: Upload to cloud storage
if [ ! -z "$AWS_S3_BUCKET" ]; then
    echo -e "${BLUE}☁️ Uploading to S3...${NC}"
    aws s3 cp "$BACKUP_DIR/$BACKUP_NAME.tar.gz" "s3://$AWS_S3_BUCKET/backups/"
    
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✅ Backup uploaded to S3${NC}"
    else
        echo -e "${YELLOW}⚠️ S3 upload failed${NC}"
    fi
fi

echo -e "\n${GREEN}🎉 Backup process completed for richgameio.online!${NC}"
echo -e "${YELLOW}💡 To restore this backup, run:${NC}"
echo -e "${BLUE}./infrastructure/scripts/restore.sh $BACKUP_NAME${NC}"

