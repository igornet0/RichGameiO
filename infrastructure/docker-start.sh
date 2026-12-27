#!/bin/bash

# RichGameiO Docker Startup Script
echo "🐳 Starting RichGameiO with Docker..."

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

echo -e "${GREEN}✅ All dependencies found${NC}"

# Parse command line arguments
ENVIRONMENT="dev"
DETACHED=false
BUILD=false

while [[ $# -gt 0 ]]; do
    case $1 in
        --env)
            ENVIRONMENT="$2"
            shift 2
            ;;
        -d|--detach)
            DETACHED=true
            shift
            ;;
        --build)
            BUILD=true
            shift
            ;;
        -h|--help)
            echo "Usage: $0 [OPTIONS]"
            echo ""
            echo "Options:"
            echo "  --env ENV     Environment to run (dev|full|prod) [default: dev]"
            echo "  -d, --detach  Run in detached mode"
            echo "  --build       Force rebuild of images"
            echo "  -h, --help    Show this help message"
            exit 0
            ;;
        *)
            echo -e "${RED}Unknown option: $1${NC}"
            exit 1
            ;;
    esac
done

# Set compose file based on environment
case $ENVIRONMENT in
    "dev")
        COMPOSE_FILE="docker/docker-compose.dev.yml"
        echo -e "${BLUE}🔧 Starting development environment...${NC}"
        ;;
    "full")
        COMPOSE_FILE="docker/docker-compose.full.yml"
        echo -e "${BLUE}🚀 Starting full environment with Nginx...${NC}"
        ;;
    "prod")
        COMPOSE_FILE="docker/docker-compose.prod.yml"
        echo -e "${BLUE}🏭 Starting production environment...${NC}"
        ;;
    *)
        echo -e "${RED}❌ Invalid environment: $ENVIRONMENT${NC}"
        echo "Valid environments: dev, full, prod"
        exit 1
        ;;
esac

# Check if compose file exists
if [ ! -f "$COMPOSE_FILE" ]; then
    echo -e "${RED}❌ Compose file not found: $COMPOSE_FILE${NC}"
    exit 1
fi

# Build arguments
DOCKER_ARGS="-f $COMPOSE_FILE"

if [ "$BUILD" = true ]; then
    DOCKER_ARGS="$DOCKER_ARGS --build"
fi

if [ "$DETACHED" = true ]; then
    DOCKER_ARGS="$DOCKER_ARGS -d"
fi

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo -e "${YELLOW}📝 Creating .env file...${NC}"
    cat > .env << EOF
# Environment settings
DEBUG=true
SECRET_KEY=dev-secret-key-change-in-production
HOST=0.0.0.0
PORT=8000

# Database passwords (change in production!)
POSTGRES_PASSWORD=richgameio_password
MONGODB_PASSWORD=richgameio_password
REDIS_PASSWORD=richgameio_password

# TON Blockchain
TON_NETWORK=testnet
MANIFEST_URL=http://localhost:8000/api/wallet/manifest

# CORS Origins
ALLOWED_ORIGINS=["http://localhost:3000","http://127.0.0.1:3000","http://localhost:8080","http://127.0.0.1:8080"]
EOF
    echo -e "${GREEN}✅ Created .env file with default settings${NC}"
fi

# Stop any running containers first
echo -e "${YELLOW}🛑 Stopping any existing containers...${NC}"
docker-compose -f $COMPOSE_FILE down --remove-orphans

# Start services
echo -e "${BLUE}🚀 Starting services...${NC}"
eval "docker-compose $DOCKER_ARGS up"

# If running in detached mode, show status
if [ "$DETACHED" = true ]; then
    echo -e "\n${GREEN}✅ Services started successfully!${NC}"
    
    # Wait a moment for services to start
    sleep 5
    
    # Show service status
    echo -e "\n${BLUE}📊 Service Status:${NC}"
    docker-compose -f $COMPOSE_FILE ps
    
    # Show URLs
    echo -e "\n${GREEN}🌐 Available URLs:${NC}"
    
    case $ENVIRONMENT in
        "dev")
            echo -e "🎮 Frontend:      ${GREEN}http://localhost:3000${NC}"
            echo -e "🔧 Backend API:   ${GREEN}http://localhost:8000${NC}"
            echo -e "📖 API Docs:      ${GREEN}http://localhost:8000/api/docs${NC}"
            echo -e "📝 WhiteList:     ${GREEN}http://localhost:8000/whitelist${NC}"
            ;;
        "full")
            echo -e "🎮 Frontend:      ${GREEN}http://localhost:3000${NC}"
            echo -e "🔧 Backend API:   ${GREEN}http://localhost:8000${NC}"
            echo -e "🌐 Nginx Proxy:   ${GREEN}http://localhost:8080${NC}"
            echo -e "📖 API Docs:      ${GREEN}http://localhost:8000/api/docs${NC}"
            ;;
        "prod")
            echo -e "🌐 Production:    ${GREEN}https://your-domain.com${NC}"
            echo -e "🔧 Health Check:  ${GREEN}http://localhost/health${NC}"
            ;;
    esac
    
    echo -e "\n${BLUE}📊 Database Connections:${NC}"
    echo -e "🐘 PostgreSQL:    ${GREEN}localhost:5432${NC} (richgameio/richgameio_password)"
    echo -e "🍃 MongoDB:       ${GREEN}localhost:27017${NC} (richgameio/richgameio_password)"
    echo -e "🔴 Redis:         ${GREEN}localhost:6379${NC} (password: richgameio_password)"
    
    echo -e "\n${YELLOW}📝 Useful Commands:${NC}"
    echo -e "View logs:        ${BLUE}docker-compose -f $COMPOSE_FILE logs -f${NC}"
    echo -e "Stop services:    ${BLUE}docker-compose -f $COMPOSE_FILE down${NC}"
    echo -e "Restart service:  ${BLUE}docker-compose -f $COMPOSE_FILE restart <service>${NC}"
    echo -e "Shell access:     ${BLUE}docker-compose -f $COMPOSE_FILE exec <service> bash${NC}"
fi
