#!/bin/bash

# RichGameiO Setup Script with UV
echo "🚀 Setting up RichGameiO Web Platform with UV..."

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo "❌ UV is not installed. Installing UV..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    source $HOME/.cargo/env
fi

# Create project directory structure
echo "📁 Creating project structure..."
mkdir -p backend/{api/routes,core,models,services,websocket,blockchain}
mkdir -p frontend/{src/{components,pages,hooks,services,utils},public}
mkdir -p tests/{backend,frontend}
mkdir -p docs
mkdir -p scripts
mkdir -p static

# Initialize UV project
echo "🔧 Initializing UV project..."
uv sync

# Install development dependencies
echo "📦 Installing development dependencies..."
uv add --group dev pytest pytest-asyncio black isort mypy ruff pre-commit

# Install test dependencies  
echo "🧪 Installing test dependencies..."
uv add --group test pytest pytest-asyncio pytest-cov httpx

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "🔐 Creating .env file..."
    cat > .env << EOF
# Development settings
DEBUG=true
SECRET_KEY=your-super-secret-key-change-in-production
HOST=127.0.0.1
PORT=8000

# Database
DATABASE_URL=postgresql://user:password@localhost/richgameio
MONGODB_URL=mongodb://localhost:27017
MONGODB_DATABASE=richgameio

# Redis
REDIS_URL=redis://localhost:6379

# TON Blockchain
TON_NETWORK=testnet
MANIFEST_URL=https://your-domain.com/tonconnect-manifest.json

# Bot tokens (optional for web version)
TOKEN_BOT_GAME=your-telegram-bot-token
LINK_BOT_GAME=https://t.me/your_bot

# Game settings
STARTING_BALANCE=1000
WORLD_EVENT_INTERVAL=3600
EOF
    echo "✅ Created .env file with default settings"
fi

# Setup pre-commit hooks
echo "🪝 Setting up pre-commit hooks..."
uv run pre-commit install

# Create basic gitignore
if [ ! -f .gitignore ]; then
    echo "📝 Creating .gitignore..."
    cat > .gitignore << EOF
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual environments
.env
.venv
env/
venv/
ENV/
env.bak/
venv.bak/

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# Database
*.db
*.sqlite3

# Logs
*.log
logs/

# OS
.DS_Store
Thumbs.db

# Frontend
node_modules/
npm-debug.log*
yarn-debug.log*
yarn-error.log*
.pnpm-debug.log*
dist/
.parcel-cache/

# Testing
.coverage
htmlcov/
.pytest_cache/
.tox/

# Deployment
*.pid
*.sock
EOF
fi

echo "✅ RichGameiO setup complete!"
echo ""
echo "🎮 Next steps:"
echo "1. Activate the virtual environment: source .venv/bin/activate"
echo "2. Or use UV commands: uv run python backend/main.py"
echo "3. Set up your database (PostgreSQL/MongoDB)"
echo "4. Update .env file with your actual credentials"
echo "5. Run the development server: uv run uvicorn backend.main:app --reload"
echo ""
echo "📚 Useful UV commands:"
echo "  uv sync                    # Install dependencies"
echo "  uv add <package>           # Add new dependency"
echo "  uv add --group dev <pkg>   # Add dev dependency"
echo "  uv run <command>           # Run command in virtual env"
echo "  uv python install 3.12    # Install Python version"
echo "  uv lock                    # Update lock file"


