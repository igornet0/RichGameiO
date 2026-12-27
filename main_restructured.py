"""
RichGameiO - Restructured Entry Point
Main entry point for the restructured RichGameiO project
"""
import sys
import asyncio
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def main():
    """Main entry point with application selection"""
    if len(sys.argv) < 2:
        print("🎮 RichGameiO - Virtual Millionaire Game")
        print("\nUsage: python main_restructured.py <app> [options]")
        print("\nAvailable applications:")
        print("  web       - Web platform (FastAPI + React)")
        print("  telegram  - Telegram bot (legacy)")
        print("  docker    - Docker management")
        print("\nExamples:")
        print("  python main_restructured.py web")
        print("  python main_restructured.py telegram")
        print("  python main_restructured.py docker --env dev")
        return
    
    app_name = sys.argv[1]
    
    if app_name == "web":
        from apps.web.main import main as web_main
        web_main()
    
    elif app_name == "telegram":
        from apps.telegram.bot.main import main as telegram_main
        telegram_main()
    
    elif app_name == "docker":
        import subprocess
        docker_args = sys.argv[2:] if len(sys.argv) > 2 else []
        subprocess.run(["./infrastructure/docker/docker-start.sh"] + docker_args)
    
    else:
        print(f"❌ Unknown application: {app_name}")
        print("Available: web, telegram, docker")
        sys.exit(1)

if __name__ == "__main__":
    main()

