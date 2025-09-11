#!/usr/bin/env python3
"""
Cross-platform PCoIP FPS Research Monitor Launcher
Works on macOS, Windows, and Linux
"""

import os
import sys
import subprocess
import platform
from pathlib import Path

def check_python_version():
    """Ensure we have a compatible Python version"""
    if sys.version_info < (3, 8):
        print("❌ Error: Python 3.8 or higher is required")
        print(f"   Current version: {sys.version}")
        sys.exit(1)
    print(f"✅ Python {sys.version.split()[0]} - Compatible")

def find_python_executable():
    """Find the appropriate Python executable"""
    # Try different common Python executable names
    candidates = ['python3', 'python', 'py']
    
    for candidate in candidates:
        try:
            result = subprocess.run([candidate, '--version'], 
                                  capture_output=True, text=True)
            if result.returncode == 0 and 'Python 3.' in result.stdout:
                return candidate
        except FileNotFoundError:
            continue
    
    return 'python3'  # Default fallback

def setup_virtual_environment():
    """Set up virtual environment if it doesn't exist"""
    venv_dir = Path("pcoip_env")
    python_exe = find_python_executable()
    
    if not venv_dir.exists():
        print("🔧 Creating virtual environment...")
        try:
            subprocess.run([python_exe, '-m', 'venv', 'pcoip_env'], check=True)
            print("✅ Virtual environment created")
        except subprocess.CalledProcessError:
            print("❌ Failed to create virtual environment")
            return False
    else:
        print("✅ Virtual environment exists")
    
    return True

def get_activation_command():
    """Get the command to activate virtual environment"""
    system = platform.system()
    
    if system == "Windows":
        return ["pcoip_env\\Scripts\\python.exe"]
    else:  # macOS and Linux
        return ["pcoip_env/bin/python"]

def install_dependencies():
    """Install required dependencies"""
    activation_cmd = get_activation_command()
    
    print("🔍 Checking dependencies...")
    
    # Check if dependencies are already installed
    try:
        result = subprocess.run(
            activation_cmd + ['-c', 'import matplotlib, rich, psutil; print("All dependencies available")'],
            capture_output=True, text=True
        )
        if result.returncode == 0:
            print("✅ All dependencies available")
            return True
    except subprocess.CalledProcessError:
        pass
    
    print("📦 Installing/updating dependencies...")
    try:
        subprocess.run(
            activation_cmd + ['-m', 'pip', 'install', '-r', 'requirements.txt'],
            check=True
        )
        print("✅ Dependencies installed")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install dependencies")
        return False

def main():
    """Main launcher function"""
    print("🎯 Starting PCoIP FPS Research Monitor...")
    print("📊 Will generate graphs at 30-minute and 1-hour intervals")
    print(f"🖥️  Platform: {platform.system()} {platform.release()}")
    
    # Navigate to script directory
    script_dir = Path(__file__).parent
    os.chdir(script_dir)
    
    # Check Python version
    check_python_version()
    
    # Set up virtual environment
    if not setup_virtual_environment():
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        sys.exit(1)
    
    # Run the FPS research monitor
    print("🚀 Launching FPS Research Monitor...")
    print("")
    
    activation_cmd = get_activation_command()
    
    # Pass any command line arguments to the monitor
    monitor_args = sys.argv[1:] if len(sys.argv) > 1 else []
    
    try:
        subprocess.run(
            activation_cmd + ['fps_research_monitor.py'] + monitor_args,
            check=True
        )
    except subprocess.CalledProcessError as e:
        print(f"❌ Monitor exited with error code {e.returncode}")
        sys.exit(e.returncode)
    except KeyboardInterrupt:
        print("\n🛑 Monitor stopped by user")

if __name__ == "__main__":
    main()
