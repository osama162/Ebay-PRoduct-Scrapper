#!/usr/bin/env python3
"""
ChromeDriver Update Script
Automatically downloads and updates ChromeDriver to match your Chrome browser version.
"""

import os
import sys
import json
import zipfile
import requests
import subprocess
import platform
from pathlib import Path
from urllib.parse import urljoin

class ChromeDriverUpdater:
    def __init__(self):
        self.chromedriver_url = "https://chromedriver.storage.googleapis.com"
        self.chromedriver_dir = Path.cwd() / "chromedriver"
        self.chromedriver_path = None
        
        # Set chromedriver path based on OS
        if platform.system() == "Windows":
            self.chromedriver_path = self.chromedriver_dir / "chromedriver.exe"
        else:
            self.chromedriver_path = self.chromedriver_dir / "chromedriver"
    
    def get_chrome_version(self):
        """Get Chrome browser version from system"""
        try:
            if platform.system() == "Windows":
                # Windows registry method
                import winreg
                key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, 
                                   r"Software\Google\Chrome\BLBeacon")
                version, _ = winreg.QueryValueEx(key, "version")
                return version
            elif platform.system() == "Darwin":  # macOS
                # macOS method
                process = subprocess.Popen(
                    ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--version"],
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE
                )
                output, _ = process.communicate()
                version = output.decode().strip().split()[-1]
                return version
            else:  # Linux
                # Linux method
                process = subprocess.Popen(
                    ["google-chrome", "--version"],
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE
                )
                output, _ = process.communicate()
                version = output.decode().strip().split()[-1]
                return version
        except Exception as e:
            print(f"Error getting Chrome version: {e}")
            return None
    
    def get_chromedriver_version(self):
        """Get current ChromeDriver version if it exists"""
        if self.chromedriver_path.exists():
            try:
                result = subprocess.run(
                    [str(self.chromedriver_path), "--version"],
                    capture_output=True, text=True
                )
                if result.returncode == 0:
                    version = result.stdout.strip().split()[1]
                    return version
            except Exception as e:
                print(f"Error getting ChromeDriver version: {e}")
        return None
    
    def get_chromedriver_download_url(self, chrome_version):
        """Get ChromeDriver download URL for specific Chrome version"""
        # Extract major version number
        major_version = chrome_version.split('.')[0]
        
        # Get version list from Google
        try:
            response = requests.get(f"{self.chromedriver_url}/LATEST_RELEASE_{major_version}")
            if response.status_code == 200:
                chromedriver_version = response.text.strip()
                download_url = f"{self.chromedriver_url}/{chromedriver_version}/chromedriver_"
                
                # Add platform-specific suffix
                if platform.system() == "Windows":
                    download_url += "win32.zip"
                elif platform.system() == "Darwin":  # macOS
                    if platform.machine() == "arm64":
                        download_url += "mac_arm64.zip"
                    else:
                        download_url += "mac64.zip"
                else:  # Linux
                    download_url += "linux64.zip"
                
                return download_url, chromedriver_version
        except Exception as e:
            print(f"Error getting ChromeDriver download URL: {e}")
        
        return None, None
    
    def download_chromedriver(self, download_url):
        """Download ChromeDriver from URL"""
        try:
            print(f"Downloading ChromeDriver from: {download_url}")
            
            # Create chromedriver directory if it doesn't exist
            self.chromedriver_dir.mkdir(exist_ok=True)
            
            # Download the file
            response = requests.get(download_url, stream=True)
            response.raise_for_status()
            
            zip_path = self.chromedriver_dir / "chromedriver.zip"
            with open(zip_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            # Extract the zip file
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(self.chromedriver_dir)
            
            # Remove the zip file
            zip_path.unlink()
            
            # Make executable on Unix systems
            if platform.system() != "Windows":
                os.chmod(self.chromedriver_path, 0o755)
            
            print("ChromeDriver downloaded and extracted successfully!")
            return True
            
        except Exception as e:
            print(f"Error downloading ChromeDriver: {e}")
            return False
    
    def update_chromedriver(self):
        """Main update function"""
        print("🔍 Checking Chrome browser version...")
        chrome_version = self.get_chrome_version()
        
        if not chrome_version:
            print("❌ Could not determine Chrome version. Please make sure Chrome is installed.")
            return False
        
        print(f"✅ Chrome version: {chrome_version}")
        
        current_chromedriver_version = self.get_chromedriver_version()
        if current_chromedriver_version:
            print(f"📋 Current ChromeDriver version: {current_chromedriver_version}")
        
        print("🔍 Finding compatible ChromeDriver...")
        download_url, chromedriver_version = self.get_chromedriver_download_url(chrome_version)
        
        if not download_url:
            print("❌ Could not find compatible ChromeDriver version.")
            return False
        
        print(f"✅ Found ChromeDriver version: {chromedriver_version}")
        
        # Check if update is needed
        if current_chromedriver_version == chromedriver_version:
            print("✅ ChromeDriver is already up to date!")
            return True
        
        print("🔄 Updating ChromeDriver...")
        if self.download_chromedriver(download_url):
            print(f"✅ ChromeDriver updated successfully to version {chromedriver_version}")
            print(f"📁 Location: {self.chromedriver_path}")
            return True
        else:
            print("❌ Failed to update ChromeDriver.")
            return False
    
    def cleanup_old_versions(self):
        """Clean up old ChromeDriver files"""
        try:
            if self.chromedriver_dir.exists():
                for file_path in self.chromedriver_dir.iterdir():
                    if file_path.name != self.chromedriver_path.name:
                        file_path.unlink()
                        print(f"🗑️ Removed old file: {file_path.name}")
        except Exception as e:
            print(f"Warning: Could not cleanup old files: {e}")

def main():
    print("🚀 ChromeDriver Updater")
    print("=" * 40)
    
    updater = ChromeDriverUpdater()
    
    try:
        success = updater.update_chromedriver()
        if success:
            updater.cleanup_old_versions()
            print("\n🎉 ChromeDriver update completed successfully!")
        else:
            print("\n❌ ChromeDriver update failed.")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n⏹️ Update cancelled by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\n💥 Unexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
