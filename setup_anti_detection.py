#!/usr/bin/env python3
"""
Setup Script for Advanced Anti-Detection System

This script automatically installs all required dependencies and sets up
the anti-detection system for eBay scraping.
"""

import subprocess
import sys
import os
import platform


def run_command(command, description):
    """Run a command and handle errors"""
    print(f"🔧 {description}...")
    try:
        result = subprocess.run(command, shell=True,
                                check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        if e.stdout:
            print(f"   stdout: {e.stdout}")
        if e.stderr:
            print(f"   stderr: {e.stderr}")
        return False


def check_python_version():
    """Check if Python version is compatible"""
    print("🐍 Checking Python version...")

    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"❌ Python 3.8+ required, found {version.major}.{version.minor}")
        return False

    print(
        f"✅ Python {version.major}.{version.minor}.{version.micro} is compatible")
    return True


def install_pip_dependencies():
    """Install Python dependencies via pip"""
    print("\n📦 Installing Python dependencies...")

    # Upgrade pip first
    if not run_command("python -m pip install --upgrade pip", "Upgrading pip"):
        return False

    # Install requirements
    if not run_command("pip install -r requirements.txt", "Installing requirements"):
        return False

    return True


def install_system_dependencies():
    """Install system-specific dependencies"""
    print("\n🖥️  Installing system dependencies...")

    system = platform.system().lower()

    if system == "windows":
        return install_windows_dependencies()
    elif system == "darwin":  # macOS
        return install_macos_dependencies()
    elif system == "linux":
        return install_linux_dependencies()
    else:
        print(f"⚠️  Unknown system: {system}")
        return True


def install_windows_dependencies():
    """Install Windows-specific dependencies"""
    print("   Windows detected")

    # Check if Chrome is installed
    chrome_paths = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        os.path.expanduser(
            r"~\AppData\Local\Google\Chrome\Application\chrome.exe")
    ]

    chrome_installed = any(os.path.exists(path) for path in chrome_paths)

    if chrome_installed:
        print("✅ Chrome is already installed")
        return True

    print("⚠️  Chrome not found. Please install Chrome manually:")
    print("   Download from: https://www.google.com/chrome/")
    print("   Or use winget: winget install Google.Chrome")

    return True


def install_macos_dependencies():
    """Install macOS-specific dependencies"""
    print("   macOS detected")

    # Check if Homebrew is installed
    if not run_command("which brew", "Checking Homebrew"):
        print("⚠️  Homebrew not found. Installing...")
        install_command = '/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"'
        if not run_command(install_command, "Installing Homebrew"):
            return False

    # Install Chrome
    if not run_command("brew install --cask google-chrome", "Installing Chrome"):
        return False

    return True


def install_linux_dependencies():
    """Install Linux-specific dependencies"""
    print("   Linux detected")

    # Detect package manager
    if os.path.exists("/etc/debian_version"):
        # Debian/Ubuntu
        if not run_command("sudo apt-get update", "Updating package list"):
            return False
        if not run_command("sudo apt-get install -y chromium-browser", "Installing Chromium"):
            return False
    elif os.path.exists("/etc/redhat-release"):
        # RHEL/CentOS/Fedora
        if not run_command("sudo dnf install -y chromium", "Installing Chromium"):
            return False
    elif os.path.exists("/etc/arch-release"):
        # Arch Linux
        if not run_command("sudo pacman -S --noconfirm chromium", "Installing Chromium"):
            return False
    else:
        print("⚠️  Unknown Linux distribution. Please install Chrome/Chromium manually")

    return True


def verify_installation():
    """Verify that all components are working"""
    print("\n🔍 Verifying installation...")

    # Test imports
    test_imports = [
        ("flask", "Flask"),
        ("requests", "requests"),
        ("selenium", "selenium"),
        ("cloudscraper", "cloudscraper"),
        ("undetected_chromedriver", "undetected-chromedriver"),
        ("fake_useragent", "fake_useragent")
    ]

    all_imports_working = True

    for module, name in test_imports:
        try:
            __import__(module)
            print(f"✅ {name} imported successfully")
        except ImportError as e:
            print(f"❌ {name} import failed: {e}")
            all_imports_working = False

    if not all_imports_working:
        return False

    # Test Chrome/Chromium
    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options

        options = Options()
        options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')

        driver = webdriver.Chrome(options=options)
        driver.quit()
        print("✅ Chrome/Chromium WebDriver working")

    except Exception as e:
        print(f"❌ Chrome/Chromium WebDriver test failed: {e}")
        print("   Please ensure Chrome/Chromium is properly installed")
        return False

    return True


def create_config_files():
    """Create configuration files if they don't exist"""
    print("\n📝 Creating configuration files...")

    # Create downloads folder
    if not os.path.exists("downloads"):
        os.makedirs("downloads")
        print("✅ Created downloads folder")

    # Create debug folder
    if not os.path.exists("debug"):
        os.makedirs("debug")
        print("✅ Created debug folder")

    return True


def run_test():
    """Run a quick test to verify everything works"""
    print("\n🧪 Running quick test...")

    try:
        result = subprocess.run([sys.executable, "test_anti_detection.py"],
                                capture_output=True, text=True, timeout=60)

        if result.returncode == 0:
            print("✅ Test completed successfully")
            return True
        else:
            print(f"❌ Test failed with return code {result.returncode}")
            if result.stderr:
                print(f"   Error: {result.stderr}")
            return False

    except subprocess.TimeoutExpired:
        print("❌ Test timed out")
        return False
    except Exception as e:
        print(f"❌ Test error: {e}")
        return False


def main():
    """Main setup function"""
    print("🚀 Setting up Advanced Anti-Detection System")
    print("=" * 50)

    # Check Python version
    if not check_python_version():
        print("\n❌ Setup failed: Python version incompatible")
        sys.exit(1)

    # Install dependencies
    if not install_pip_dependencies():
        print("\n❌ Setup failed: Python dependencies installation failed")
        sys.exit(1)

    if not install_system_dependencies():
        print("\n❌ Setup failed: System dependencies installation failed")
        sys.exit(1)

    # Verify installation
    if not verify_installation():
        print("\n❌ Setup failed: Installation verification failed")
        sys.exit(1)

    # Create config files
    if not create_config_files():
        print("\n❌ Setup failed: Configuration file creation failed")
        sys.exit(1)

    # Run test
    if not run_test():
        print(
            "\n⚠️  Setup completed but test failed. You may need to troubleshoot manually.")
    else:
        print("\n✅ Setup completed successfully!")

    print("\n🎯 Your anti-detection system is ready!")
    print("\n💡 Next steps:")
    print("   1. Configure proxies in proxy_config.py (optional)")
    print("   2. Run: python app.py")
    print("   3. Open http://localhost:5000 in your browser")
    print("   4. Start scraping eBay products!")

    print("\n🔧 If you encounter issues:")
    print("   - Check the debug folder for logs")
    print("   - Run: python test_anti_detection.py")
    print("   - Review the ANTI_DETECTION_GUIDE.md")


if __name__ == "__main__":
    main()
