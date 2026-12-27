#!/bin/bash

# RichGameiO Development Start Script
echo "🚀 Starting RichGameiO Development Environment..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to check if port is in use
port_in_use() {
    lsof -i :$1 >/dev/null 2>&1
}

# Check dependencies
echo -e "${BLUE}📋 Checking dependencies...${NC}"

if ! command_exists docker; then
    echo -e "${RED}❌ Docker is not installed${NC}"
    exit 1
fi

if ! command_exists docker-compose; then
    echo -e "${RED}❌ Docker Compose is not installed${NC}"
    exit 1
fi

if ! command_exists uv; then
    echo -e "${RED}❌ UV is not installed${NC}"
    echo -e "${YELLOW}Installing UV...${NC}"
    curl -LsSf https://astral.sh/uv/install.sh | sh
    source $HOME/.cargo/env
fi

if ! command_exists npm; then
    echo -e "${RED}❌ Node.js/npm is not installed${NC}"
    exit 1
fi

echo -e "${GREEN}✅ All dependencies found${NC}"

# Start databases with Docker Compose
echo -e "${BLUE}🐳 Starting databases...${NC}"
docker-compose up -d postgres mongodb redis

# Wait for databases to be ready
echo -e "${YELLOW}⏳ Waiting for databases to be ready...${NC}"
sleep 10

# Check if databases are running
if ! docker-compose ps | grep -q "postgres.*Up"; then
    echo -e "${RED}❌ PostgreSQL failed to start${NC}"
    exit 1
fi

if ! docker-compose ps | grep -q "mongodb.*Up"; then
    echo -e "${RED}❌ MongoDB failed to start${NC}"
    exit 1
fi

if ! docker-compose ps | grep -q "redis.*Up"; then
    echo -e "${RED}❌ Redis failed to start${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Databases are running${NC}"

# Update .env file for development
echo -e "${BLUE}🔧 Updating configuration...${NC}"
cat > .env << EOF
# Development settings
DEBUG=true
SECRET_KEY=dev-secret-key-change-in-production
HOST=127.0.0.1
PORT=8000

# Database URLs for Docker containers
DATABASE_URL=postgresql://richgameio:richgameio_password@localhost:5432/richgameio
MONGODB_URL=mongodb://richgameio:richgameio_password@localhost:27017
MONGODB_DATABASE=richgameio

# Redis
REDIS_URL=redis://:richgameio_password@localhost:6379

# TON Blockchain
TON_NETWORK=testnet
MANIFEST_URL=http://localhost:8000/api/wallet/manifest

# Game settings
STARTING_BALANCE=1000
WORLD_EVENT_INTERVAL=3600

# CORS Origins
ALLOWED_ORIGINS=["http://localhost:3000","http://127.0.0.1:3000","http://localhost:5173","http://127.0.0.1:5173"]
EOF

# Install Python dependencies
echo -e "${BLUE}📦 Installing Python dependencies...${NC}"
uv sync

# Install Node.js dependencies
echo -e "${BLUE}📦 Installing Node.js dependencies...${NC}"
cd frontend && npm install && cd ..

# Start backend server
echo -e "${BLUE}🔧 Starting backend server...${NC}"
if port_in_use 8000; then
    echo -e "${YELLOW}⚠️ Port 8000 is already in use, killing existing process...${NC}"
    pkill -f "uvicorn.*8000" || true
    sleep 2
fi

uv run uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000 &
BACKEND_PID=$!

# Start frontend server
echo -e "${BLUE}⚛️ Starting frontend server...${NC}"
if port_in_use 3000; then
    echo -e "${YELLOW}⚠️ Port 3000 is already in use, killing existing process...${NC}"
    pkill -f "vite.*3000" || true
    sleep 2
fi

cd frontend && npm run dev &
FRONTEND_PID=$!
cd ..

# Wait a moment for servers to start
sleep 5

# Check if services are running
echo -e "${BLUE}🔍 Checking services...${NC}"

if port_in_use 8000; then
    echo -e "${GREEN}✅ Backend API running on http://127.0.0.1:8000${NC}"
else
    echo -e "${RED}❌ Backend failed to start${NC}"
fi

if port_in_use 3000; then
    echo -e "${GREEN}✅ Frontend running on http://localhost:3000${NC}"
else
    echo -e "${RED}❌ Frontend failed to start${NC}"
fi

# Display service URLs
echo -e "\n${GREEN}🎉 RichGameiO Development Environment Started!${NC}"
echo -e "\n${BLUE}📋 Service URLs:${NC}"
echo -e "🎮 Game Interface:     ${GREEN}http://localhost:3000${NC}"
echo -e "🔧 Backend API:        ${GREEN}http://127.0.0.1:8000${NC}"
echo -e "📖 API Documentation:  ${GREEN}http://127.0.0.1:8000/api/docs${NC}"
echo -e "🔍 ReDoc:              ${GREEN}http://127.0.0.1:8000/api/redoc${NC}"
echo -e "💾 Database Status:    ${GREEN}docker-compose ps${NC}"

echo -e "\n${BLUE}📊 Database Connections:${NC}"
echo -e "🐘 PostgreSQL:         ${GREEN}localhost:5432${NC} (richgameio/richgameio_password)"
echo -e "🍃 MongoDB:            ${GREEN}localhost:27017${NC} (richgameio/richgameio_password)"
echo -e "🔴 Redis:              ${GREEN}localhost:6379${NC} (password: richgameio_password)"

echo -e "\n${YELLOW}📝 Development Commands:${NC}"
echo -e "Stop services:         ${BLUE}./scripts/dev-stop.sh${NC}"
echo -e "View logs:             ${BLUE}docker-compose logs -f${NC}"
echo -e "Database shell:        ${BLUE}docker-compose exec postgres psql -U richgameio -d richgameio${NC}"
echo -e "MongoDB shell:         ${BLUE}docker-compose exec mongodb mongosh -u richgameio -p richgameio_password${NC}"

echo -e "\n${GREEN}🚀 Happy coding! Your virtual millionaire empire awaits!${NC}"

# Keep script running and handle Ctrl+C
trap 'echo -e "\n${YELLOW}🛑 Shutting down development environment...${NC}"; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; docker-compose stop; exit 0' INT

# Wait for user input or processes to end
wait

