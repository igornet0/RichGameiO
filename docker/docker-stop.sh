#!/bin/bash

# RichGameiO Docker Stop Script
echo "🛑 Stopping RichGameiO Docker services..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Parse command line arguments
ENVIRONMENT="dev"
REMOVE_VOLUMES=false

while [[ $# -gt 0 ]]; do
    case $1 in
        --env)
            ENVIRONMENT="$2"
            shift 2
            ;;
        --volumes)
            REMOVE_VOLUMES=true
            shift
            ;;
        -h|--help)
            echo "Usage: $0 [OPTIONS]"
            echo ""
            echo "Options:"
            echo "  --env ENV     Environment to stop (dev|full|prod|all) [default: dev]"
            echo "  --volumes     Remove volumes (WARNING: This will delete all data!)"
            echo "  -h, --help    Show this help message"
            exit 0
            ;;
        *)
            echo -e "${RED}Unknown option: $1${NC}"
            exit 1
            ;;
    esac
done

# Function to stop environment
stop_environment() {
    local env=$1
    local compose_file="docker/docker-compose.$env.yml"
    
    if [ -f "$compose_file" ]; then
        echo -e "${BLUE}🛑 Stopping $env environment...${NC}"
        
        if [ "$REMOVE_VOLUMES" = true ]; then
            docker-compose -f "$compose_file" down -v --remove-orphans
            echo -e "${YELLOW}⚠️  Removed volumes for $env environment${NC}"
        else
            docker-compose -f "$compose_file" down --remove-orphans
        fi
        
        echo -e "${GREEN}✅ Stopped $env environment${NC}"
    else
        echo -e "${YELLOW}⚠️  Compose file not found: $compose_file${NC}"
    fi
}

# Stop based on environment
case $ENVIRONMENT in
    "dev")
        stop_environment "dev"
        ;;
    "full")
        stop_environment "full"
        ;;
    "prod")
        stop_environment "prod"
        ;;
    "all")
        echo -e "${BLUE}🛑 Stopping all environments...${NC}"
        stop_environment "dev"
        stop_environment "full"
        stop_environment "prod"
        ;;
    *)
        echo -e "${RED}❌ Invalid environment: $ENVIRONMENT${NC}"
        echo "Valid environments: dev, full, prod, all"
        exit 1
        ;;
esac

# Clean up unused resources
echo -e "${BLUE}🧹 Cleaning up unused Docker resources...${NC}"
docker system prune -f

# Show final status
echo -e "\n${GREEN}✅ All services stopped successfully!${NC}"

# Show remaining containers (if any)
RUNNING_CONTAINERS=$(docker ps -q --filter "name=richgameio")
if [ ! -z "$RUNNING_CONTAINERS" ]; then
    echo -e "\n${YELLOW}⚠️  Still running RichGameiO containers:${NC}"
    docker ps --filter "name=richgameio"
else
    echo -e "\n${GREEN}✅ No RichGameiO containers running${NC}"
fi

# Show volume information
if [ "$REMOVE_VOLUMES" = true ]; then
    echo -e "\n${RED}⚠️  All data has been removed!${NC}"
else
    VOLUMES=$(docker volume ls -q --filter "name=richgameio")
    if [ ! -z "$VOLUMES" ]; then
        echo -e "\n${BLUE}💾 Preserved volumes:${NC}"
        docker volume ls --filter "name=richgameio"
        echo -e "\n${YELLOW}💡 To remove all data, use: ./docker-stop.sh --volumes${NC}"
    fi
fi

