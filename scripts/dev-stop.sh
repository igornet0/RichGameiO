#!/bin/bash

# RichGameiO Development Stop Script
echo "🛑 Stopping RichGameiO Development Environment..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Stop backend server
echo -e "${BLUE}🔧 Stopping backend server...${NC}"
pkill -f "uvicorn.*8000" || true

# Stop frontend server
echo -e "${BLUE}⚛️ Stopping frontend server...${NC}"
pkill -f "vite.*3000" || true
pkill -f "npm.*dev" || true

# Stop Docker containers
echo -e "${BLUE}🐳 Stopping databases...${NC}"
docker-compose stop

echo -e "${GREEN}✅ All services stopped${NC}"

# Optional: Remove containers and volumes
read -p "Do you want to remove database containers and data? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${YELLOW}🗑️ Removing containers and volumes...${NC}"
    docker-compose down -v
    echo -e "${GREEN}✅ Containers and data removed${NC}"
else
    echo -e "${BLUE}💾 Database data preserved${NC}"
fi

echo -e "${GREEN}🎉 Development environment stopped!${NC}"

