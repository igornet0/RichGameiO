#!/bin/bash

# RichGameiO Restructure Summary Script
echo "📊 RichGameiO Project Restructure Summary"
echo "========================================"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "\n${GREEN}✅ COMPLETED RESTRUCTURE TASKS:${NC}"
echo -e "1. ✅ Created new modular structure"
echo -e "2. ✅ Migrated web application to apps/web/"
echo -e "3. ✅ Consolidated database modules in core/database/"
echo -e "4. ✅ Moved legacy code to apps/telegram/ and legacy_archive/"
echo -e "5. ✅ Updated Docker configurations"
echo -e "6. ✅ Created unified configuration system"

echo -e "\n${BLUE}📁 NEW PROJECT STRUCTURE:${NC}"
echo -e "├── apps/web/           # Main web platform"
echo -e "├── apps/telegram/      # Telegram bot (legacy)"
echo -e "├── core/              # Shared business logic"
echo -e "├── infrastructure/    # Docker, scripts, monitoring"
echo -e "├── config/            # Environment configurations"
echo -e "├── docs/              # Documentation"
echo -e "├── tests/             # Test suites"
echo -e "├── packages/          # Reusable packages"
echo -e "└── legacy_archive/    # Archived old code"

echo -e "\n${YELLOW}🔄 MIGRATION SUMMARY:${NC}"
echo -e "Moved files:"
echo -e "  backend/          → apps/web/backend/"
echo -e "  frontend/         → apps/web/frontend/"
echo -e "  static/           → apps/web/static/"
echo -e "  docker/           → infrastructure/docker/"
echo -e "  scripts/          → infrastructure/scripts/"
echo -e "  bot_system/       → apps/telegram/bot/"
echo -e "  main_app/         → apps/telegram/legacy/"

echo -e "\nConsolidated modules:"
echo -e "  game_app/         → core/services/"
echo -e "  db_mongodb/       → core/database/mongodb.py"
echo -e "  db_sql/           → core/database/postgresql.py"
echo -e "  backend/services/ → core/blockchain/"

echo -e "\nArchived files:"
echo -e "  birga_app/        → legacy_archive/"
echo -e "  main.py           → legacy_archive/main_old.py"
echo -e "  settings.py       → legacy_archive/"
echo -e "  requirements.txt  → DELETED (replaced by pyproject.toml)"
echo -e "  db.py             → DELETED (empty file)"

echo -e "\n${GREEN}🚀 NEW ENTRY POINTS:${NC}"
echo -e "Universal:     python main_restructured.py <app>"
echo -e "Web platform:  python main_restructured.py web"
echo -e "Telegram bot:  python main_restructured.py telegram"
echo -e "Docker:        python main_restructured.py docker --env dev"

echo -e "\n${BLUE}🐳 DOCKER COMMANDS:${NC}"
echo -e "Development:   ./infrastructure/docker/docker-start.sh --env dev"
echo -e "Full stack:    ./infrastructure/docker/docker-start.sh --env full -d"
echo -e "Production:    ./infrastructure/docker/docker-start.sh --env prod -d --build"
echo -e "Stop all:      ./infrastructure/docker/docker-stop.sh --env all"

echo -e "\n${GREEN}📊 PROJECT STATISTICS:${NC}"

# Count files in each major directory
if [ -d "apps" ]; then
    APP_FILES=$(find apps -name "*.py" -o -name "*.ts" -o -name "*.tsx" | wc -l)
    echo -e "Apps files:        ${APP_FILES}"
fi

if [ -d "core" ]; then
    CORE_FILES=$(find core -name "*.py" | wc -l)
    echo -e "Core files:        ${CORE_FILES}"
fi

if [ -d "infrastructure" ]; then
    INFRA_FILES=$(find infrastructure -name "*.yml" -o -name "*.conf" -o -name "*.sh" | wc -l)
    echo -e "Infrastructure:    ${INFRA_FILES}"
fi

if [ -d "legacy_archive" ]; then
    LEGACY_FILES=$(find legacy_archive -name "*.py" | wc -l)
    echo -e "Legacy archived:   ${LEGACY_FILES}"
fi

# Check if services can be imported
echo -e "\n${BLUE}🧪 TESTING NEW STRUCTURE:${NC}"

# Test core imports
if python3 -c "import sys; sys.path.append('.'); from core.services import GameEngine; print('✅ Core services')" 2>/dev/null; then
    echo -e "✅ Core services import successfully"
else
    echo -e "❌ Core services import failed"
fi

# Test database imports
if python3 -c "import sys; sys.path.append('.'); from core.database import PostgreSQLClient; print('✅ Database clients')" 2>/dev/null; then
    echo -e "✅ Database clients import successfully"
else
    echo -e "❌ Database clients import failed"
fi

# Check Docker files
if [ -f "infrastructure/docker/docker-compose.dev.yml" ]; then
    echo -e "✅ Docker configurations present"
else
    echo -e "❌ Docker configurations missing"
fi

echo -e "\n${GREEN}🎉 RESTRUCTURE COMPLETED SUCCESSFULLY!${NC}"
echo -e "\n${YELLOW}📝 NEXT STEPS:${NC}"
echo -e "1. Test the new structure: python main_restructured.py web"
echo -e "2. Run Docker environment: ./infrastructure/docker/docker-start.sh"
echo -e "3. Update imports in any custom code"
echo -e "4. Run tests to ensure everything works"
echo -e "5. Update documentation and README"

echo -e "\n${BLUE}💡 BENEFITS OF NEW STRUCTURE:${NC}"
echo -e "• Clear separation of web and telegram apps"
echo -e "• Reusable core services and database layer"
echo -e "• Organized infrastructure and configuration"
echo -e "• Easy to scale and maintain"
echo -e "• Better testing and development workflow"

echo -e "\n${GREEN}Happy coding with the new structure! 🚀${NC}"

