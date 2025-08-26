#!/usr/bin/env python3
"""
Recall Trading Agent - Easy Startup Script
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def check_dependencies():
    """Check if required dependencies are installed"""
    try:
        import requests
        import flask
        import openai
        import schedule
        print("✅ All dependencies are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Please run: pip install -r requirements.txt")
        return False

def check_config():
    """Check if configuration files exist"""
    config_files = ['.env', 'portfolio_config.json']
    missing_files = []
    
    for file in config_files:
        if not Path(file).exists():
            missing_files.append(file)
    
    if missing_files:
        print(f"❌ Missing configuration files: {', '.join(missing_files)}")
        print("Please copy config.env to .env and update with your API keys")
        return False
    
    print("✅ Configuration files found")
    return True

def check_api_keys():
    """Check if API keys are configured"""
    try:
        from env_config import RECALL_API_KEY
        
        if not RECALL_API_KEY or RECALL_API_KEY == 'your_recall_api_key_here':
            print("❌ RECALL_API_KEY not configured")
            return False
        
        print("✅ API keys configured")
        return True
    except Exception as e:
        print(f"❌ Error checking API keys: {e}")
        return False

def start_web_dashboard():
    """Start the web dashboard"""
    print("\n🚀 Starting Recall Trading Agent Web Dashboard...")
    print("📊 Dashboard will be available at: http://localhost:5000")
    print("🔧 API endpoints at: http://localhost:5000/api/")
    print("\nPress Ctrl+C to stop the server")
    
    try:
        subprocess.run([sys.executable, "web_interface.py"])
    except KeyboardInterrupt:
        print("\n👋 Shutting down...")
    except Exception as e:
        print(f"❌ Error starting web dashboard: {e}")

def start_portfolio_manager():
    """Start the portfolio manager in CLI mode"""
    print("\n🤖 Starting Recall Trading Agent (CLI Mode)...")
    print("📈 Portfolio manager will run rebalancing automatically")
    print("\nPress Ctrl+C to stop")
    
    try:
        subprocess.run([sys.executable, "portfolio_manager.py"])
    except KeyboardInterrupt:
        print("\n👋 Shutting down...")
    except Exception as e:
        print(f"❌ Error starting portfolio manager: {e}")

def main():
    """Main function"""
    print("🎯 Recall Trading Agent")
    print("=" * 50)
    
    # Check prerequisites
    if not check_dependencies():
        return
    
    if not check_config():
        return
    
    if not check_api_keys():
        return
    
    print("\n🎉 All checks passed! Ready to start.")
    
    # Ask user for mode
    print("\nChoose your mode:")
    print("1. Web Dashboard (Recommended)")
    print("2. CLI Portfolio Manager")
    print("3. Exit")
    
    while True:
        choice = input("\nEnter your choice (1-3): ").strip()
        
        if choice == '1':
            start_web_dashboard()
            break
        elif choice == '2':
            start_portfolio_manager()
            break
        elif choice == '3':
            print("👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice. Please enter 1, 2, or 3.")

if __name__ == "__main__":
    main()
