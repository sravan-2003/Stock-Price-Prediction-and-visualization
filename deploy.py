#!/usr/bin/env python3
"""
Deployment script for Stock Advisor application
"""

import subprocess
import sys
import os

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        print(f"Error output: {e.stderr}")
        return None

def main():
    print("🚀 Stock Advisor Deployment Script")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not os.path.exists('app.py'):
        print("❌ app.py not found. Please run this script from the project root directory.")
        sys.exit(1)
    
    print("📦 Project structure verified")
    
    # Install dependencies
    print("\n📥 Installing dependencies...")
    result = run_command("pip install -r requirements.txt", "Installing Python packages")
    if not result:
        print("❌ Failed to install dependencies. Please check requirements.txt")
        sys.exit(1)
    
    # Test the application
    print("\n🧪 Testing application...")
    result = run_command("python test_app.py", "Running application tests")
    if not result:
        print("⚠️  Application tests failed, but continuing with deployment...")
    
    print("\n🎉 Deployment preparation completed!")
    print("\n📋 Next steps:")
    print("1. Push your code to GitHub")
    print("2. Deploy to Railway: https://railway.app")
    print("3. Or deploy to Render: https://render.com")
    print("4. Or deploy to Heroku: https://heroku.com")
    print("\n📁 Source code ZIP file: stock-advisor-source.zip")
    print("\n🌐 Your application will be available at the provided deployment URL")

if __name__ == "__main__":
    main()

