#!/usr/bin/env python3
"""
Test script for ChromeDriver version check functionality
"""

import platform
import subprocess
import sys

def test_chrome_version_detection():
    """Test Chrome version detection on different platforms"""
    print("🔍 Testing Chrome version detection...")
    
    try:
        if platform.system() == "Windows":
            print("Platform: Windows")
            try:
                import winreg
                key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, 
                                   r"Software\Google\Chrome\BLBeacon")
                chrome_version, _ = winreg.QueryValueEx(key, "version")
                print(f"✅ Chrome version (registry): {chrome_version}")
            except ImportError:
                print("❌ winreg module not available")
            except Exception as e:
                print(f"❌ Registry method failed: {e}")
                # Try command line fallback
                try:
                    process = subprocess.Popen(
                        ["chrome", "--version"],
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE
                    )
                    output, _ = process.communicate()
                    if process.returncode == 0:
                        version = output.decode().strip().split()[-1]
                        print(f"✅ Chrome version (command line): {version}")
                    else:
                        print("❌ Command line method failed")
                except Exception as e2:
                    print(f"❌ Command line fallback failed: {e2}")
                    
        elif platform.system() == "Darwin":  # macOS
            print("Platform: macOS")
            try:
                process = subprocess.Popen(
                    ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--version"],
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE
                )
                output, _ = process.communicate()
                if process.returncode == 0:
                    version = output.decode().strip().split()[-1]
                    print(f"✅ Chrome version: {version}")
                else:
                    print("❌ Failed to get Chrome version")
            except Exception as e:
                print(f"❌ Error: {e}")
                
        else:  # Linux
            print("Platform: Linux")
            try:
                process = subprocess.Popen(
                    ["google-chrome", "--version"],
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE
                )
                output, _ = process.communicate()
                if process.returncode == 0:
                    version = output.decode().strip().split()[-1]
                    print(f"✅ Chrome version: {version}")
                else:
                    print("❌ Failed to get Chrome version")
            except Exception as e:
                print(f"❌ Error: {e}")
                
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

def test_chromedriver_version_detection():
    """Test ChromeDriver version detection"""
    print("\n🔍 Testing ChromeDriver version detection...")
    
    try:
        # Check if chromedriver exists in current directory or PATH
        chromedriver_paths = [
            "./chromedriver/chromedriver.exe" if platform.system() == "Windows" else "./chromedriver/chromedriver",
            "chromedriver.exe" if platform.system() == "Windows" else "chromedriver"
        ]
        
        chromedriver_version = None
        for path in chromedriver_paths:
            try:
                print(f"Trying path: {path}")
                result = subprocess.run(
                    [path, "--version"],
                    capture_output=True, text=True, timeout=10
                )
                if result.returncode == 0:
                    chromedriver_version = result.stdout.strip().split()[1]
                    print(f"✅ ChromeDriver version: {chromedriver_version}")
                    break
                else:
                    print(f"❌ Path {path} failed with return code {result.returncode}")
            except FileNotFoundError:
                print(f"❌ Path {path} not found")
            except subprocess.TimeoutExpired:
                print(f"❌ Path {path} timed out")
            except Exception as e:
                print(f"❌ Path {path} error: {e}")
        
        if not chromedriver_version:
            print("❌ No ChromeDriver found")
            
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

def test_platform_detection():
    """Test platform detection"""
    print("\n🔍 Testing platform detection...")
    print(f"Platform: {platform.system()}")
    print(f"Machine: {platform.machine()}")
    print(f"Architecture: {platform.architecture()}")
    print(f"Python version: {sys.version}")

if __name__ == "__main__":
    print("🚀 ChromeDriver Test Script")
    print("=" * 40)
    
    test_platform_detection()
    test_chrome_version_detection()
    test_chromedriver_version_detection()
    
    print("\n✅ Test completed!")
