# RichGameiO Makefile
# Управление Docker контейнерами и операциями проекта

.PHONY: help build run stop clean test lint format install deploy backup

# Colors for output
RED := \033[0;31m
GREEN := \033[0;32m
YELLOW := \033[1;33m
BLUE := \033[0;34m
NC := \033[0m # No Color

# Default environment
ENV ?= dev
COMPOSE_FILE = infrastructure/docker/docker-compose.$(ENV).yml

# Project settings
PROJECT_NAME := RichgameIO
DOMAIN := richgameio.online
BACKUP_DIR := /opt/richgameio-backups

# Default target
.DEFAULT_GOAL := help

## 📋 Help - Show available commands
help:
	@echo "$(BLUE)🎮 RichGameiO Makefile Commands$(NC)"
	@echo "=================================="
	@echo ""
	@echo "$(GREEN)🐳 Docker Commands:$(NC)"
	@echo "  make build [ENV=dev|full|prod]  - Build Docker images"
	@echo "  make run [ENV=dev|full|prod]    - Run containers"
	@echo "  make stop [ENV=dev|full|prod]   - Stop containers"
	@echo "  make restart [ENV=dev|full|prod] - Restart containers"
	@echo "  make logs [ENV=dev|full|prod]   - View logs"
	@echo "  make shell SERVICE=backend     - Access container shell"
	@echo ""
	@echo "$(GREEN)🔧 Development Commands:$(NC)"
	@echo "  make install                   - Install all dependencies"
	@echo "  make dev                       - Start development environment"
	@echo "  make test                      - Run all tests"
	@echo "  make lint                      - Run linting"
	@echo "  make format                    - Format code"
	@echo ""
	@echo "$(GREEN)🚀 Production Commands:$(NC)"
	@echo "  make prod                      - Deploy to production"
	@echo "  make deploy                    - Full production deployment"
	@echo "  make backup                    - Create backup"
	@echo "  make ssl                       - Setup SSL certificates"
	@echo ""
	@echo "$(GREEN)🧹 Maintenance Commands:$(NC)"
	@echo "  make clean                     - Clean Docker resources"
	@echo "  make reset                     - Reset everything (DANGER)"
	@echo "  make status                    - Show system status"
	@echo "  make health                    - Health check all services"
	@echo ""
	@echo "$(YELLOW)📝 Examples:$(NC)"
	@echo "  make run ENV=dev              - Run development"
	@echo "  make run ENV=full             - Run with Nginx"
	@echo "  make run ENV=prod             - Run production"
	@echo "  make shell SERVICE=postgres   - Access database"

## 🐳 Docker Build Commands

## Build Docker images
build:
	@echo "$(BLUE)🔨 Building Docker images for $(ENV) environment...$(NC)"
	@if [ ! -f "$(COMPOSE_FILE)" ]; then \
		echo "$(RED)❌ Compose file not found: $(COMPOSE_FILE)$(NC)"; \
		exit 1; \
	fi
	docker-compose -f $(COMPOSE_FILE) build
	@echo "$(GREEN)✅ Build completed for $(ENV) environment$(NC)"

## Build without cache
build-no-cache:
	@echo "$(BLUE)🔨 Building Docker images without cache...$(NC)"
	docker-compose -f $(COMPOSE_FILE) build --no-cache
	@echo "$(GREEN)✅ Build completed without cache$(NC)"

## Pull latest images
pull:
	@echo "$(BLUE)📥 Pulling latest Docker images...$(NC)"
	docker-compose -f $(COMPOSE_FILE) pull
	@echo "$(GREEN)✅ Images pulled successfully$(NC)"

## 🚀 Docker Run Commands

## Run containers
run:
	@echo "$(BLUE)🚀 Starting $(ENV) environment...$(NC)"
	@if [ ! -f "$(COMPOSE_FILE)" ]; then \
		echo "$(RED)❌ Compose file not found: $(COMPOSE_FILE)$(NC)"; \
		exit 1; \
	fi
	docker-compose -f $(COMPOSE_FILE) up -d
	@echo "$(GREEN)✅ $(ENV) environment started$(NC)"
	@make status

## Run in foreground
run-fg:
	@echo "$(BLUE)🚀 Starting $(ENV) environment in foreground...$(NC)"
	docker-compose -f $(COMPOSE_FILE) up

## Run specific service
run-service:
	@if [ -z "$(SERVICE)" ]; then \
		echo "$(RED)❌ Please specify SERVICE. Example: make run-service SERVICE=backend$(NC)"; \
		exit 1; \
	fi
	@echo "$(BLUE)🚀 Starting $(SERVICE) service...$(NC)"
	docker-compose -f $(COMPOSE_FILE) up -d $(SERVICE)

## Stop containers
stop:
	@echo "$(BLUE)🛑 Stopping $(ENV) environment...$(NC)"
	docker-compose -f $(COMPOSE_FILE) down
	@echo "$(GREEN)✅ $(ENV) environment stopped$(NC)"

## Stop and remove volumes (DANGER)
stop-volumes:
	@echo "$(RED)⚠️ Stopping $(ENV) environment and removing volumes...$(NC)"
	@read -p "This will DELETE ALL DATA. Are you sure? (y/N): " confirm && [ "$$confirm" = "y" ]
	docker-compose -f $(COMPOSE_FILE) down -v
	@echo "$(YELLOW)⚠️ $(ENV) environment stopped and volumes removed$(NC)"

## Restart containers
restart:
	@echo "$(BLUE)🔄 Restarting $(ENV) environment...$(NC)"
	docker-compose -f $(COMPOSE_FILE) restart
	@echo "$(GREEN)✅ $(ENV) environment restarted$(NC)"

## 📊 Monitoring Commands

## View logs
logs:
	@echo "$(BLUE)📋 Viewing logs for $(ENV) environment...$(NC)"
	docker-compose -f $(COMPOSE_FILE) logs -f

## View logs for specific service
logs-service:
	@if [ -z "$(SERVICE)" ]; then \
		echo "$(RED)❌ Please specify SERVICE. Example: make logs-service SERVICE=backend$(NC)"; \
		exit 1; \
	fi
	@echo "$(BLUE)📋 Viewing logs for $(SERVICE)...$(NC)"
	docker-compose -f $(COMPOSE_FILE) logs -f $(SERVICE)

## Show container status
status:
	@echo "$(BLUE)📊 Container Status:$(NC)"
	@docker-compose -f $(COMPOSE_FILE) ps
	@echo ""
	@echo "$(BLUE)💾 Volume Usage:$(NC)"
	@docker system df
	@echo ""
	@echo "$(BLUE)🌐 Available URLs ($(ENV)):$(NC)"
	@if [ "$(ENV)" = "dev" ]; then \
		echo "🎮 Frontend:    http://localhost:3000"; \
		echo "🔧 Backend:     http://localhost:8000"; \
		echo "📖 API Docs:    http://localhost:8000/api/docs"; \
		echo "📝 WhiteList:   http://localhost:8000/whitelist"; \
	elif [ "$(ENV)" = "full" ]; then \
		echo "🌐 Nginx Proxy: http://localhost:8080"; \
		echo "🎮 Frontend:    http://localhost:3000"; \
		echo "🔧 Backend:     http://localhost:8000"; \
	elif [ "$(ENV)" = "prod" ]; then \
		echo "🌐 Production:  https://$(DOMAIN)"; \
		echo "📝 WhiteList:   https://$(DOMAIN)/whitelist"; \
		echo "📖 API Docs:    https://$(DOMAIN)/api/docs"; \
	fi

## Health check all services
health:
	@echo "$(BLUE)❤️ Health Check for $(ENV) environment...$(NC)"
	@if [ "$(ENV)" = "prod" ]; then \
		curl -s -f https://$(DOMAIN)/health && echo "$(GREEN)✅ Production health OK$(NC)" || echo "$(RED)❌ Production health FAIL$(NC)"; \
		curl -s -f https://$(DOMAIN)/api/health && echo "$(GREEN)✅ API health OK$(NC)" || echo "$(RED)❌ API health FAIL$(NC)"; \
	else \
		curl -s -f http://localhost:8000/api/health && echo "$(GREEN)✅ Backend health OK$(NC)" || echo "$(RED)❌ Backend health FAIL$(NC)"; \
		curl -s -f http://localhost:3000 && echo "$(GREEN)✅ Frontend health OK$(NC)" || echo "$(RED)❌ Frontend health FAIL$(NC)"; \
	fi

## Access container shell
shell:
	@if [ -z "$(SERVICE)" ]; then \
		echo "$(RED)❌ Please specify SERVICE. Example: make shell SERVICE=backend$(NC)"; \
		exit 1; \
	fi
	@echo "$(BLUE)🐚 Accessing $(SERVICE) shell...$(NC)"
	docker-compose -f $(COMPOSE_FILE) exec $(SERVICE) /bin/bash

## 🔧 Development Commands

## Install all dependencies
install:
	@echo "$(BLUE)📦 Installing dependencies...$(NC)"
	uv sync
	@echo "$(BLUE)📦 Installing frontend dependencies...$(NC)"
	cd apps/web/frontend && npm install
	@echo "$(GREEN)✅ All dependencies installed$(NC)"

## Start development environment
dev:
	@echo "$(BLUE)🔧 Starting development environment...$(NC)"
	@make run ENV=dev
	@echo "$(GREEN)✅ Development environment ready!$(NC)"
	@echo "$(YELLOW)🎮 Game: http://localhost:3000$(NC)"
	@echo "$(YELLOW)🔧 API:  http://localhost:8000/api/docs$(NC)"

## Run tests
test:
	@echo "$(BLUE)🧪 Running tests...$(NC)"
	@echo "$(BLUE)Testing backend...$(NC)"
	uv run pytest tests/ -v
	@echo "$(BLUE)Testing frontend...$(NC)"
	cd apps/web/frontend && npm test
	@echo "$(GREEN)✅ All tests completed$(NC)"

## Run backend tests only
test-backend:
	@echo "$(BLUE)🧪 Running backend tests...$(NC)"
	uv run pytest tests/unit/ tests/integration/ -v

## Run frontend tests only
test-frontend:
	@echo "$(BLUE)🧪 Running frontend tests...$(NC)"
	cd apps/web/frontend && npm test

## Lint code
lint:
	@echo "$(BLUE)🔍 Linting code...$(NC)"
	@echo "$(BLUE)Linting backend...$(NC)"
	uv run ruff apps/web/backend/ core/
	uv run mypy apps/web/backend/ core/
	@echo "$(BLUE)Linting frontend...$(NC)"
	cd apps/web/frontend && npm run lint
	@echo "$(GREEN)✅ Linting completed$(NC)"

## Format code
format:
	@echo "$(BLUE)🎨 Formatting code...$(NC)"
	@echo "$(BLUE)Formatting backend...$(NC)"
	uv run black apps/web/backend/ core/
	uv run isort apps/web/backend/ core/
	@echo "$(BLUE)Formatting frontend...$(NC)"
	cd apps/web/frontend && npm run format 2>/dev/null || echo "Frontend format not configured"
	@echo "$(GREEN)✅ Code formatting completed$(NC)"

## 🚀 Production Commands

## Deploy to production
prod:
	@echo "$(BLUE)🚀 Deploying to production ($(DOMAIN))...$(NC)"
	@make build ENV=prod
	@make run ENV=prod
	@echo "$(GREEN)✅ Production deployment completed$(NC)"
	@echo "$(YELLOW)🌐 Live at: https://$(DOMAIN)$(NC)"

## Full production deployment with domain setup
deploy:
	@echo "$(BLUE)🚀 Full production deployment for $(DOMAIN)...$(NC)"
	@if [ "$$(id -u)" != "0" ]; then \
		echo "$(RED)❌ Production deployment requires root privileges$(NC)"; \
		echo "$(YELLOW)Run: sudo make deploy$(NC)"; \
		exit 1; \
	fi
	./infrastructure/scripts/deploy-production.sh
	@echo "$(GREEN)✅ Full deployment completed$(NC)"

## Setup domain and SSL
ssl:
	@echo "$(BLUE)🔒 Setting up SSL for $(DOMAIN)...$(NC)"
	@if [ "$$(id -u)" != "0" ]; then \
		echo "$(RED)❌ SSL setup requires root privileges$(NC)"; \
		echo "$(YELLOW)Run: sudo make ssl$(NC)"; \
		exit 1; \
	fi
	./infrastructure/scripts/setup-domain.sh
	@echo "$(GREEN)✅ SSL setup completed$(NC)"

## Create backup
backup:
	@echo "$(BLUE)💾 Creating backup...$(NC)"
	./infrastructure/scripts/backup.sh
	@echo "$(GREEN)✅ Backup completed$(NC)"

## 🧹 Maintenance Commands

## Clean Docker resources
clean:
	@echo "$(BLUE)🧹 Cleaning Docker resources...$(NC)"
	docker system prune -f
	docker volume prune -f
	@echo "$(GREEN)✅ Docker cleanup completed$(NC)"

## Deep clean (remove everything)
clean-all:
	@echo "$(RED)⚠️ Deep cleaning all Docker resources...$(NC)"
	@read -p "This will remove ALL Docker data. Continue? (y/N): " confirm && [ "$$confirm" = "y" ]
	docker-compose -f infrastructure/docker/docker-compose.dev.yml down -v 2>/dev/null || true
	docker-compose -f infrastructure/docker/docker-compose.full.yml down -v 2>/dev/null || true
	docker-compose -f infrastructure/docker/docker-compose.prod.yml down -v 2>/dev/null || true
	docker system prune -a -f
	docker volume prune -f
	@echo "$(YELLOW)⚠️ Deep cleanup completed$(NC)"

## Reset project (DANGER - removes all data)
reset:
	@echo "$(RED)💀 DANGER: This will reset EVERYTHING$(NC)"
	@read -p "Type 'RESET' to confirm: " confirm && [ "$$confirm" = "RESET" ]
	@make clean-all
	rm -rf apps/web/frontend/node_modules/
	rm -rf .venv/
	@echo "$(RED)💀 Project reset completed$(NC)"

## 📊 Database Commands

## Database shell access
db-shell:
	@echo "$(BLUE)🗄️ Accessing database shell...$(NC)"
	docker-compose -f $(COMPOSE_FILE) exec postgres psql -U richgameio -d richgameio

## MongoDB shell access
mongo-shell:
	@echo "$(BLUE)🍃 Accessing MongoDB shell...$(NC)"
	docker-compose -f $(COMPOSE_FILE) exec mongodb mongosh -u richgameio -p richgameio_password

## Redis shell access
redis-shell:
	@echo "$(BLUE)🔴 Accessing Redis shell...$(NC)"
	docker-compose -f $(COMPOSE_FILE) exec redis redis-cli -a richgameio_password

## Database backup
db-backup:
	@echo "$(BLUE)💾 Creating database backup...$(NC)"
	mkdir -p backups
	docker-compose -f $(COMPOSE_FILE) exec postgres pg_dump -U richgameio richgameio > backups/postgres-$(shell date +%Y%m%d-%H%M%S).sql
	@echo "$(GREEN)✅ Database backup completed$(NC)"

## 🔧 Development Shortcuts

## Quick development start
dev-quick:
	@echo "$(BLUE)⚡ Quick development start...$(NC)"
	@make install
	@make build ENV=dev
	@make run ENV=dev
	@echo "$(GREEN)✅ Development environment ready!$(NC)"

## Frontend development
frontend:
	@echo "$(BLUE)⚛️ Starting frontend development...$(NC)"
	cd apps/web/frontend && npm run dev

## Backend development
backend:
	@echo "$(BLUE)🔧 Starting backend development...$(NC)"
	uv run uvicorn apps.web.main:app --reload --host 127.0.0.1 --port 8000

## Build frontend for production
build-frontend:
	@echo "$(BLUE)⚛️ Building frontend for production...$(NC)"
	cd apps/web/frontend && npm ci --only=production && npm run build
	@echo "$(GREEN)✅ Frontend build completed$(NC)"

## 🚀 Environment-specific Commands

## Development environment
dev-env:
	@make run ENV=dev

## Full environment with Nginx
full-env:
	@make run ENV=full

## Production environment
prod-env:
	@make run ENV=prod

## 📋 Utility Commands

## Show project information
info:
	@echo "$(BLUE)📊 RichGameiO Project Information$(NC)"
	@echo "=================================="
	@echo "Project:     $(PROJECT_NAME)"
	@echo "Domain:      $(DOMAIN)"
	@echo "Environment: $(ENV)"
	@echo "Compose:     $(COMPOSE_FILE)"
	@echo ""
	@echo "$(BLUE)📁 Project Structure:$(NC)"
	@tree -L 2 -I 'node_modules|__pycache__|.git|.venv' . || ls -la

## Check prerequisites
check:
	@echo "$(BLUE)📋 Checking prerequisites...$(NC)"
	@command -v docker >/dev/null 2>&1 && echo "$(GREEN)✅ Docker$(NC)" || echo "$(RED)❌ Docker$(NC)"
	@command -v docker-compose >/dev/null 2>&1 && echo "$(GREEN)✅ Docker Compose$(NC)" || echo "$(RED)❌ Docker Compose$(NC)"
	@command -v uv >/dev/null 2>&1 && echo "$(GREEN)✅ UV$(NC)" || echo "$(RED)❌ UV$(NC)"
	@command -v npm >/dev/null 2>&1 && echo "$(GREEN)✅ Node.js/npm$(NC)" || echo "$(RED)❌ Node.js/npm$(NC)"
	@command -v curl >/dev/null 2>&1 && echo "$(GREEN)✅ curl$(NC)" || echo "$(RED)❌ curl$(NC)"

## Update project
update:
	@echo "$(BLUE)🔄 Updating project...$(NC)"
	git pull origin main
	@make install
	@make build ENV=$(ENV)
	@echo "$(GREEN)✅ Project updated$(NC)"

## 🔍 Debug Commands

## Show container stats
stats:
	@echo "$(BLUE)📊 Container Statistics:$(NC)"
	docker stats --no-stream

## Show detailed container info
inspect:
	@if [ -z "$(SERVICE)" ]; then \
		echo "$(RED)❌ Please specify SERVICE. Example: make inspect SERVICE=backend$(NC)"; \
		exit 1; \
	fi
	@echo "$(BLUE)🔍 Inspecting $(SERVICE) container...$(NC)"
	docker-compose -f $(COMPOSE_FILE) exec $(SERVICE) env
	@echo ""
	docker inspect $$(docker-compose -f $(COMPOSE_FILE) ps -q $(SERVICE))

## Show network information
network:
	@echo "$(BLUE)🌐 Network Information:$(NC)"
	docker network ls
	@echo ""
	@echo "$(BLUE)🔗 Container Networks:$(NC)"
	docker-compose -f $(COMPOSE_FILE) ps --format "table {{.Name}}\t{{.Ports}}"

## 🎯 Predefined Environment Commands

## All-in-one development
dev-all: install build-dev run-dev
	@echo "$(GREEN)🎉 Complete development environment ready!$(NC)"

## All-in-one production
prod-all: build-frontend build-prod run-prod
	@echo "$(GREEN)🎉 Production deployment completed!$(NC)"

## 🔧 Aliases for common operations

# Short aliases
up: run
down: stop
build-dev:
	@make build ENV=dev
build-full:
	@make build ENV=full
build-prod:
	@make build ENV=prod
run-dev:
	@make run ENV=dev
run-full:
	@make run ENV=full
run-prod:
	@make run ENV=prod
stop-dev:
	@make stop ENV=dev
stop-full:
	@make stop ENV=full
stop-prod:
	@make stop ENV=prod

## 📱 Quick Commands

## One-command development start
start:
	@echo "$(GREEN)🚀 Starting RichGameiO...$(NC)"
	@make check
	@make dev-quick

## One-command production deployment
launch:
	@echo "$(GREEN)🚀 Launching RichGameiO to production...$(NC)"
	@make prod-all
	@echo "$(GREEN)🎊 RichGameiO is now live at https://$(DOMAIN)!$(NC)"

## Emergency stop all environments
emergency-stop:
	@echo "$(RED)🚨 Emergency stop - all environments$(NC)"
	docker stop $$(docker ps -q) 2>/dev/null || true
	@echo "$(YELLOW)⚠️ All containers stopped$(NC)"

## Show this help
h: help

## 🎮 Game-specific Commands

## Initialize game data
init-game:
	@echo "$(BLUE)🎮 Initializing game data...$(NC)"
	docker-compose -f $(COMPOSE_FILE) exec backend python -c "from core.services import item_service, business_service; print('✅ Game services initialized')"

## Create world event
create-event:
	@if [ -z "$(TYPE)" ]; then \
		echo "$(RED)❌ Please specify TYPE. Example: make create-event TYPE=cyberattack$(NC)"; \
		exit 1; \
	fi
	@echo "$(BLUE)🌍 Creating world event: $(TYPE)$(NC)"
	docker-compose -f $(COMPOSE_FILE) exec backend python -c "from core.services import game_engine; event = game_engine.create_world_event('$(TYPE)'); print(f'✅ Event created: {event[\"title\"]}')"

## Show game statistics
game-stats:
	@echo "$(BLUE)📊 Game Statistics:$(NC)"
	docker-compose -f $(COMPOSE_FILE) exec backend python -c "from core.services import game_engine; stats = game_engine.get_game_statistics(); print(f'Events: {stats[\"total_events\"]}, Active: {stats[\"active_events\"]}')"

## 🔧 Maintenance Shortcuts

## Quick restart of specific service
quick-restart:
	@if [ -z "$(SERVICE)" ]; then \
		echo "$(RED)❌ Please specify SERVICE. Example: make quick-restart SERVICE=backend$(NC)"; \
		exit 1; \
	fi
	@echo "$(BLUE)⚡ Quick restart: $(SERVICE)$(NC)"
	docker-compose -f $(COMPOSE_FILE) restart $(SERVICE)
	@echo "$(GREEN)✅ $(SERVICE) restarted$(NC)"

## View real-time logs
tail:
	@if [ -z "$(SERVICE)" ]; then \
		echo "$(BLUE)📋 Viewing all logs...$(NC)"; \
		docker-compose -f $(COMPOSE_FILE) logs -f --tail=100; \
	else \
		echo "$(BLUE)📋 Viewing $(SERVICE) logs...$(NC)"; \
		docker-compose -f $(COMPOSE_FILE) logs -f --tail=100 $(SERVICE); \
	fi

## Execute command in container
exec:
	@if [ -z "$(SERVICE)" ] || [ -z "$(CMD)" ]; then \
		echo "$(RED)❌ Please specify SERVICE and CMD. Example: make exec SERVICE=backend CMD='python --version'$(NC)"; \
		exit 1; \
	fi
	@echo "$(BLUE)⚡ Executing in $(SERVICE): $(CMD)$(NC)"
	docker-compose -f $(COMPOSE_FILE) exec $(SERVICE) $(CMD)

## 🎯 Complete Workflows

## Full development workflow
dev-workflow:
	@echo "$(GREEN)🔄 Starting full development workflow...$(NC)"
	@make check
	@make install
	@make format
	@make lint
	@make test-backend
	@make build ENV=dev
	@make run ENV=dev
	@make health ENV=dev
	@echo "$(GREEN)🎉 Development workflow completed!$(NC)"

## Full production workflow
prod-workflow:
	@echo "$(GREEN)🔄 Starting full production workflow...$(NC)"
	@make check
	@make test
	@make build-frontend
	@make build ENV=prod
	@make backup
	@make run ENV=prod
	@make health ENV=prod
	@echo "$(GREEN)🎉 Production workflow completed!$(NC)"
	@echo "$(YELLOW)🌐 Live at: https://$(DOMAIN)$(NC)"

## 📋 Documentation Commands

## Generate API documentation
docs:
	@echo "$(BLUE)📚 Generating API documentation...$(NC)"
	@make run ENV=dev
	@sleep 5
	curl -s http://localhost:8000/openapi.json > docs/api/openapi.json
	@echo "$(GREEN)✅ API documentation generated$(NC)"

## Open API docs in browser
docs-open:
	@echo "$(BLUE)📖 Opening API documentation...$(NC)"
	@if [ "$(ENV)" = "prod" ]; then \
		open https://$(DOMAIN)/api/docs; \
	else \
		open http://localhost:8000/api/docs; \
	fi

## 🔍 Advanced Debug Commands

## Show environment variables
env:
	@echo "$(BLUE)🔧 Environment Variables for $(ENV):$(NC)"
	@if [ -f "config/environments/$(ENV).env" ]; then \
		cat config/environments/$(ENV).env; \
	else \
		echo "$(YELLOW)⚠️ Environment file not found: config/environments/$(ENV).env$(NC)"; \
	fi

## Show Docker compose config
config:
	@echo "$(BLUE)🐳 Docker Compose Configuration for $(ENV):$(NC)"
	docker-compose -f $(COMPOSE_FILE) config

## Performance monitoring
perf:
	@echo "$(BLUE)📊 Performance Monitoring:$(NC)"
	@make stats
	@echo ""
	@echo "$(BLUE)💾 Disk Usage:$(NC)"
	df -h
	@echo ""
	@echo "$(BLUE)🧠 Memory Usage:$(NC)"
	free -h

## Security scan
security:
	@echo "$(BLUE)🔒 Security Scan:$(NC)"
	@echo "$(BLUE)Checking SSL certificate...$(NC)"
	@if [ "$(ENV)" = "prod" ]; then \
		curl -s https://$(DOMAIN) -o /dev/null && echo "$(GREEN)✅ SSL OK$(NC)" || echo "$(RED)❌ SSL FAIL$(NC)"; \
	fi
	@echo "$(BLUE)Checking for vulnerabilities...$(NC)"
	docker run --rm -v $(PWD):/app clair-scanner:latest || echo "$(YELLOW)⚠️ Security scanner not available$(NC)"
