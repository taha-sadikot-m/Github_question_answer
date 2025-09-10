#!/usr/bin/env python3
"""
Setup script for GitHub Repository Q&A System
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"📦 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e.stderr}")
        return False

def check_prerequisites():
    """Check if required tools are installed"""
    print("🔍 Checking prerequisites...")
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ is required")
        return False
    print(f"✅ Python {sys.version.split()[0]} found")
    
    # Check Git
    try:
        subprocess.run(["git", "--version"], capture_output=True, check=True)
        print("✅ Git found")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ Git not found. Please install Git first.")
        return False
    
    return True

def install_dependencies():
    """Install required Python packages"""
    print("📦 Installing Python dependencies...")
    
    # Upgrade pip first
    if not run_command(f'"{sys.executable}" -m pip install --upgrade pip', "Upgrading pip"):
        return False
    
    # Install requirements
    if not run_command(f'"{sys.executable}" -m pip install -r requirements.txt', "Installing dependencies"):
        return False
    
    return True

def setup_environment():
    """Set up environment file"""
    env_example = Path('.env.example')
    env_file = Path('.env')
    
    if env_example.exists() and not env_file.exists():
        print("📝 Creating environment file...")
        try:
            env_content = env_example.read_text()
            env_file.write_text(env_content)
            print("✅ Environment file created (.env)")
            print("💡 You can edit .env to add your OpenAI API key for enhanced features")
        except Exception as e:
            print(f"⚠️ Could not create .env file: {e}")
    
def main():
    """Main setup function"""
    print("🚀 GitHub Repository Q&A System Setup")
    print("=" * 50)
    
    # Check prerequisites
    if not check_prerequisites():
        print("\n❌ Prerequisites check failed. Please install the required tools.")
        return 1
    
    # Install dependencies
    if not install_dependencies():
        print("\n❌ Dependency installation failed.")
        return 1
    
    # Setup environment
    setup_environment()
    
    print("\n" + "=" * 50)
    print("🎉 Setup completed successfully!")
    print("\nNext steps:")
    print("1. (Optional) Edit .env file to add your OpenAI API key")
    print("2. Run the application: streamlit run app.py")
    print("3. Open your browser to http://localhost:8501")
    print("\nEnjoy exploring GitHub repositories! 🔍")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
