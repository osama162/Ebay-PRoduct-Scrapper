"""
eBay Image Downloader with Advanced Anti-Detection

This application ONLY downloads images that match the exact eBay image format:
https://i.ebayimg.com/images/g/Uo0AAOSwjuBn3XlH/s-l1600.webp

Features:
- Strict URL validation to ensure only proper eBay images are processed
- Converts thumbnail URLs to high-resolution (s-l1600) format
- Downloads images as PNG files
- WordPress/WooCommerce integration support
- ADVANCED anti-detection measures to avoid bot blocking
"""

from flask import Flask, render_template, request, jsonify, send_file
import requests
import os
import zipfile
import subprocess
import platform
from pathlib import Path
from urllib.parse import urlparse
import time
import random
from datetime import datetime
import threading
import queue
import base64
import re
from bs4 import BeautifulSoup
from config import WORDPRESS_CONFIG
import json
import hashlib
import ssl
import socket
import urllib3
from fake_useragent import UserAgent
import cloudscraper
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import undetected_chromedriver as uc

# Windows-specific imports
try:
    import winreg
except ImportError:
    winreg = None

app = Flask(__name__)

# Configure upload folder
UPLOAD_FOLDER = 'downloads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Global variables for download status
download_status = {}
download_queue = queue.Queue()

# Chrome driver management
chrome_drivers = []
driver_lock = threading.Lock()

# Enhanced User-Agent rotation with more realistic browsers
USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/121.0',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/120.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:109.0) Gecko/20100101 Firefox/121.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:109.0) Gecko/20100101 Firefox/120.0',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Edge/120.0.0.0',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Edge/119.0.0.0'
]

# Import proxy manager
try:
    from proxy_manager import get_working_proxy, report_proxy_failure, get_proxy_stats
    PROXY_MANAGER_AVAILABLE = True
except ImportError:
    PROXY_MANAGER_AVAILABLE = False

# Free proxy list (you can add more or use paid proxy services)
FREE_PROXIES = [
    # Add your proxy servers here in format: 'http://ip:port' or 'https://ip:port'
    # Example: 'http://123.45.67.89:8080'
]

# Session management for maintaining cookies and state
sessions = {}
session_lock = threading.Lock()

# Anti-detection strategies
ANTI_DETECTION_STRATEGIES = [
    'cloudscraper',
    'selenium_undetected',
    'requests_advanced',
    'selenium_stealth'
]

# Strategy performance tracking
strategy_performance = {strategy: {'success': 0, 'failure': 0,
                                   'last_used': 0} for strategy in ANTI_DETECTION_STRATEGIES}


def get_random_user_agent():
    """Get a random User-Agent from the list"""
    return random.choice(USER_AGENTS)


def get_random_proxy():
    """Get a random proxy from the list"""
    # Try proxy manager first
    if PROXY_MANAGER_AVAILABLE:
        proxy = get_working_proxy()
        if proxy:
            return proxy

    # Fall back to manual proxy list
    if FREE_PROXIES:
        return random.choice(FREE_PROXIES)
    return None


def get_session_for_url(url):
    """Get or create a session for a specific domain to maintain cookies"""
    domain = urlparse(url).netloc

    with session_lock:
        if domain not in sessions:
            sessions[domain] = {
                'session': requests.Session(),
                'created': time.time(),
                'request_count': 0,
                'last_used': time.time()
            }
            # Initialize session with anti-detection headers
            sessions[domain]['session'].headers.update(get_dynamic_headers())

        # Update session info
        sessions[domain]['last_used'] = time.time()
        sessions[domain]['request_count'] += 1

        # Rotate session if needed
        if sessions[domain]['request_count'] > 50 or (time.time() - sessions[domain]['created']) > 1800:
            sessions[domain]['session'] = requests.Session()
            sessions[domain]['session'].headers.update(get_dynamic_headers())
            sessions[domain]['created'] = time.time()
            sessions[domain]['request_count'] = 0

        return sessions[domain]['session']


def get_dynamic_headers():
    """Generate dynamic headers that change with each request"""
    # Get random User-Agent
    user_agent = get_random_user_agent()

    # Generate random Accept-Language
    languages = ['en-US,en;q=0.9', 'en-GB,en;q=0.9',
                 'en-CA,en;q=0.9', 'en-AU,en;q=0.9']
    accept_language = random.choice(languages)

    # Generate random Accept-Encoding
    encodings = ['gzip, deflate, br',
                 'gzip, deflate', 'gzip, br', 'deflate, br']
    accept_encoding = random.choice(encodings)

    # Generate random Accept
    accepts = [
        'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
        'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8'
    ]
    accept = random.choice(accepts)

    # Generate random Cache-Control
    cache_controls = ['max-age=0', 'no-cache', 'no-store', 'must-revalidate']
    cache_control = random.choice(cache_controls)

    headers = {
        'User-Agent': user_agent,
        'Accept': accept,
        'Accept-Language': accept_language,
        'Accept-Encoding': accept_encoding,
        'Cache-Control': cache_control,
        'DNT': '1',
        'Upgrade-Insecure-Requests': '1',
        'Sec-Fetch-Dest': 'document',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-Site': 'none',
        'Sec-Fetch-User': '?1',
        'Connection': 'keep-alive',
        'Pragma': 'no-cache'
    }

    # Randomly add some headers
    if random.random() > 0.5:
        headers['Sec-Ch-Ua'] = '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"'
        headers['Sec-Ch-Ua-Mobile'] = '?0'
        headers['Sec-Ch-Ua-Platform'] = '"Windows"'

    return headers


def human_like_delay(min_seconds=1, max_seconds=5):
    """Add human-like delay between requests"""
    delay = random.uniform(min_seconds, max_seconds)
    time.sleep(delay)
    return delay


def exponential_backoff_delay(attempt, base_delay=2, max_delay=60):
    """Calculate exponential backoff delay"""
    delay = min(base_delay * (2 ** attempt), max_delay)
    # Add jitter to avoid thundering herd
    jitter = random.uniform(0.8, 1.2)
    final_delay = delay * jitter
    time.sleep(final_delay)
    return final_delay


def rotate_session_headers(session):
    """Rotate headers for an existing session"""
    new_headers = get_dynamic_headers()
    session.headers.update(new_headers)

    # Randomly clear some cookies to avoid fingerprinting
    if random.random() > 0.7:
        session.cookies.clear()

    return session


def create_cloudscraper_session():
    """Create a cloudscraper session for bypassing Cloudflare protection"""
    try:
        scraper = cloudscraper.create_scraper(
            browser={
                'browser': 'chrome',
                'platform': 'windows',
                'desktop': True
            },
            delay=random.uniform(1, 3)
        )
        scraper.headers.update(get_dynamic_headers())
        return scraper
    except Exception as e:
        print(f"Failed to create cloudscraper: {e}")
        return None


def create_undetected_chrome_driver():
    """Create an undetected Chrome driver for advanced anti-detection"""
    try:
        # Check Chrome driver compatibility first
        try:
            import subprocess
            result = subprocess.run(['chromedriver', '--version'],
                                    capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                print(f"ChromeDriver version: {result.stdout.strip()}")
        except Exception as e:
            print(f"Could not check ChromeDriver version: {e}")

        options = uc.ChromeOptions()
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_argument('--disable-extensions')
        options.add_argument('--disable-plugins')
        options.add_argument('--disable-images')
        options.add_argument('--disable-javascript')
        options.add_argument('--disable-web-security')
        options.add_argument('--disable-features=VizDisplayCompositor')
        options.add_argument('--disable-ipc-flooding-protection')
        options.add_argument('--disable-background-timer-throttling')
        options.add_argument('--disable-backgrounding-occluded-windows')
        options.add_argument('--disable-renderer-backgrounding')
        options.add_argument('--disable-field-trial-config')
        options.add_argument('--disable-back-forward-cache')
        options.add_argument('--disable-http2')
        options.add_argument('--disable-quic')
        options.add_argument('--disable-gpu')
        options.add_argument('--disable-software-rasterizer')
        options.add_argument('--disable-smooth-scrolling')
        options.add_argument('--disable-threaded-animation')
        options.add_argument('--disable-threaded-scrolling')
        options.add_argument('--disable-in-process-stack-traces')
        options.add_argument('--disable-histogram-customizer')
        options.add_argument('--disable-gl-extensions')
        options.add_argument('--disable-composited-antialiasing')
        options.add_argument('--disable-logging')
        options.add_argument('--disable-default-apps')
        options.add_argument('--disable-sync')
        options.add_argument('--disable-translate')
        options.add_argument('--disable-web-resources')
        options.add_argument('--disable-client-side-phishing-detection')
        options.add_argument('--disable-component-update')
        options.add_argument('--disable-domain-reliability')
        options.add_argument('--disable-features=TranslateUI')
        options.add_argument('--disable-hang-monitor')
        options.add_argument('--disable-prompt-on-repost')
        options.add_argument('--disable-sync-preferences')
        options.add_argument('--disable-background-networking')
        options.add_argument('--disable-extensions-http-throttling')

        # Fixed window size to prevent multiple windows
        options.add_argument('--window-size=1200,800')

        # Use a single, consistent user data directory
        user_data_dir = os.path.join(os.getcwd(), 'chrome_profile')
        if not os.path.exists(user_data_dir):
            os.makedirs(user_data_dir)
        options.add_argument(f'--user-data-dir={user_data_dir}')

        # Single language and timezone to prevent conflicts
        options.add_argument('--lang=en-US')
        options.add_argument('--timezone=America/New_York')

        # Add headless mode to prevent visible windows
        options.add_argument('--headless')

        # Prevent multiple instances
        options.add_argument('--single-process')
        options.add_argument('--no-zygote')

        # Additional stability options
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--no-first-run')
        options.add_argument('--no-default-browser-check')
        options.add_argument('--disable-default-apps')

        driver = uc.Chrome(options=options)

        # Execute stealth scripts
        driver.execute_script(
            "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        driver.execute_script(
            "Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4, 5]})")
        driver.execute_script(
            "Object.defineProperty(navigator, 'languages', {get: () => ['en-US', 'en']})")
        driver.execute_script(
            "Object.defineProperty(navigator, 'platform', {get: () => 'Win32'})")

        # Track driver for cleanup
        with driver_lock:
            chrome_drivers.append(driver)

        return driver
    except Exception as e:
        print(f"Failed to create undetected Chrome driver: {e}")
        # Try to provide helpful error message
        if "session not created" in str(e) and "chromedriver" in str(e):
            print("ChromeDriver compatibility issue detected. Please ensure ChromeDriver version matches your Chrome browser version.")
            print(
                "You can download the correct version from: https://chromedriver.chromium.org/")
        return None


def cleanup_chrome_drivers():
    """Clean up all Chrome drivers to prevent memory leaks"""
    global chrome_drivers
    with driver_lock:
        for driver in chrome_drivers:
            try:
                driver.quit()
            except:
                pass
        chrome_drivers.clear()
        print("Cleaned up Chrome drivers")


def make_request_with_advanced_anti_detection(url, max_retries=3):
    """Make a request using multiple anti-detection strategies"""
    debug_info = []

    # Add human-like delay before starting
    delay = human_like_delay(2, 5)
    debug_info.append(f"Initial delay: {delay:.2f} seconds")

    # Prioritize faster strategies first to improve performance
    strategies_to_try = [
        'requests_advanced',  # Fastest
        'cloudscraper',       # Fast
        'selenium_stealth',   # Medium
        'selenium_undetected'  # Slowest but most effective
    ]

    for strategy in strategies_to_try:
        debug_info.append(f"Trying strategy: {strategy}")

        try:
            if strategy == 'cloudscraper':
                response = _try_cloudscraper(url, debug_info)
            elif strategy == 'selenium_undetected':
                response = _try_selenium_undetected(url, debug_info)
            elif strategy == 'requests_advanced':
                response = _try_requests_advanced(url, debug_info)
            elif strategy == 'selenium_stealth':
                response = _try_selenium_stealth(url, debug_info)

            if response and response.status_code == 200:
                # Check for blocking indicators
                if _is_response_blocked(response):
                    debug_info.append(
                        f"Strategy {strategy} got blocked response")
                    strategy_performance[strategy]['failure'] += 1
                    continue

                # Success
                debug_info.append(f"Strategy {strategy} succeeded")
                strategy_performance[strategy]['success'] += 1
                strategy_performance[strategy]['last_used'] = time.time()
                return response, None

        except Exception as e:
            debug_info.append(f"Strategy {strategy} failed: {str(e)}")
            strategy_performance[strategy]['failure'] += 1
            continue

    # Fallback to simple requests if all strategies fail
    debug_info.append(
        "All anti-detection strategies failed, trying simple requests fallback")
    try:
        import requests
        response = requests.get(url, timeout=30, headers=get_dynamic_headers())
        if response.status_code == 200:
            debug_info.append("Simple requests fallback succeeded")
            return response, None
    except Exception as e:
        debug_info.append(f"Simple requests fallback failed: {str(e)}")

    return None, "All anti-detection strategies failed"


def _try_cloudscraper(url, debug_info):
    """Try using cloudscraper"""
    scraper = create_cloudscraper_session()
    if not scraper:
        return None

    try:
        response = scraper.get(url, timeout=30)
        debug_info.append(f"Cloudscraper response: {response.status_code}")
        return response
    except Exception as e:
        debug_info.append(f"Cloudscraper error: {str(e)}")
        return None


def _try_selenium_undetected(url, debug_info):
    """Try using undetected Chrome driver"""
    driver = None
    try:
        driver = create_undetected_chrome_driver()
        if not driver:
            return None

        driver.get(url)

        # Wait for page to load
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )

        # Add random mouse movements and scrolling
        driver.execute_script(
            "window.scrollTo(0, arguments[0]);", random.randint(100, 500))
        time.sleep(random.uniform(1, 3))
        driver.execute_script(
            "window.scrollTo(0, arguments[0]);", random.randint(600, 1000))

        # Get page source
        page_source = driver.page_source

        # Create a mock response object
        class MockResponse:
            def __init__(self, content, status_code=200):
                self.content = content.encode('utf-8')
                self.text = content
                self.status_code = status_code
                self.headers = {}

        response = MockResponse(page_source)
        debug_info.append("Selenium undetected succeeded")
        return response

    except Exception as e:
        debug_info.append(f"Selenium undetected error: {str(e)}")
        return None
    finally:
        try:
            driver.quit()
        except:
            pass


def _try_requests_advanced(url, debug_info):
    """Try using advanced requests with multiple fallbacks"""
    for attempt in range(3):
        try:
            # Get session
            session = get_session_for_url(url)
            rotate_session_headers(session)

            # Add proxy
            proxy = get_random_proxy()
            proxies = {'http': proxy, 'https': proxy} if proxy else None

            # Make request
            response = session.get(
                url,
                proxies=proxies,
                timeout=30,
                allow_redirects=True,
                verify=True
            )

            debug_info.append(
                f"Advanced requests response: {response.status_code}")
            return response

        except Exception as e:
            debug_info.append(
                f"Advanced requests attempt {attempt + 1} failed: {str(e)}")
            if attempt < 2:
                time.sleep(random.uniform(2, 5))
                continue

    return None


def _try_selenium_stealth(url, debug_info):
    """Try using stealth Selenium"""
    try:
        options = Options()
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option(
            "excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)

        driver = webdriver.Chrome(options=options)
        driver.execute_script(
            "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

        driver.get(url)

        # Wait and scroll
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )

        # Human-like behavior
        driver.execute_script(
            "window.scrollTo(0, arguments[0]);", random.randint(100, 300))
        time.sleep(random.uniform(1, 2))
        driver.execute_script(
            "window.scrollTo(0, arguments[0]);", random.randint(400, 700))

        page_source = driver.page_source

        class MockResponse:
            def __init__(self, content, status_code=200):
                self.content = content.encode('utf-8')
                self.text = content
                self.status_code = status_code
                self.headers = {}

        response = MockResponse(page_source)
        debug_info.append("Selenium stealth succeeded")
        return response

    except Exception as e:
        debug_info.append(f"Selenium stealth error: {str(e)}")
        return None
    finally:
        try:
            driver.quit()
        except:
            pass


def _is_response_blocked(response):
    """Check if response indicates blocking"""
    blocking_indicators = [
        'pardon our interruption',
        'access denied',
        'blocked',
        'captcha',
        'too many requests',
        'rate limit',
        'bot detection',
        'suspicious activity',
        'security check',
        'verification required',
        'please wait',
        'temporary block',
        'ip blocked',
        'account suspended',
        'cloudflare',
        'checking your browser'
    ]

    # Check status code
    if response.status_code in [403, 429, 503, 509, 451]:
        return True

    # Check content
    content_lower = response.text.lower()
    for indicator in blocking_indicators:
        if indicator in content_lower:
            return True

    return False


def make_request_with_anti_detection(url, max_retries=3, use_session=True):
    """Legacy function - now redirects to advanced version"""
    return make_request_with_advanced_anti_detection(url, max_retries)


def is_ebay_product_url(url):
    """Check if the URL is an eBay product page"""
    return ('ebay.com' in url or 'ebay.co.uk' in url or 'ebay.de' in url or 'ebay.fr' in url or 'ebay.it' in url or 'ebay.es' in url or 'ebay.ca' in url or 'ebay.com.au' in url) and ('/itm/' in url or '/p/' in url)


def is_valid_ebay_image_url(url):
    """Check if the URL is a valid eBay image URL with more flexible validation"""
    # Accept various eBay image formats while maintaining security
    valid_domains = [
        'i.ebayimg.com',
        'thumbs.ebaystatic.com',
        'thumbs.ebay.com'
    ]

    # Check if URL contains a valid eBay domain
    if not any(domain in url for domain in valid_domains):
        return False

    # Accept common image formats
    valid_extensions = ['.jpg', '.jpeg', '.png', '.webp', '.gif']
    if not any(url.lower().endswith(ext) for ext in valid_extensions):
        return False

    # Basic security check - ensure it's an HTTP/HTTPS URL
    if not url.startswith(('http://', 'https://')):
        return False

    return True


def is_valid_ebay_image_url_with_debug(url, debug_info=None):
    """Check if the URL is a valid eBay image URL with detailed debugging"""
    if debug_info is None:
        return is_valid_ebay_image_url(url)

    # Accept various eBay image formats while maintaining security
    valid_domains = [
        'i.ebayimg.com',
        'thumbs.ebaystatic.com',
        'thumbs.ebay.com'
    ]

    # Check if URL contains a valid eBay domain
    domain_check = any(domain in url for domain in valid_domains)
    if not domain_check:
        debug_info.append(f"URL rejected - no valid eBay domain found: {url}")
        debug_info.append(f"  Valid domains: {valid_domains}")
        return False

    # Accept common image formats
    valid_extensions = ['.jpg', '.jpeg', '.png', '.webp', '.gif']
    extension_check = any(url.lower().endswith(ext)
                          for ext in valid_extensions)
    if not extension_check:
        debug_info.append(f"URL rejected - no valid image extension: {url}")
        debug_info.append(f"  Valid extensions: {valid_extensions}")
        return False

    # Basic security check - ensure it's an HTTP/HTTPS URL
    protocol_check = url.startswith(('http://', 'https://'))
    if not protocol_check:
        debug_info.append(f"URL rejected - not HTTP/HTTPS: {url}")
        return False

    debug_info.append(f"URL accepted: {url}")
    return True


def save_html_sample(soup, debug_info):
    """Save a sample of the HTML for debugging purposes"""
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"debug/ebay_page_{timestamp}.html"

        # Ensure debug directory exists
        os.makedirs('debug', exist_ok=True)

        # Clean up old debug files (keep only last 10)
        cleanup_debug_files()

        # Save HTML sample
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(f"<!-- eBay Page Sample - {timestamp} -->\n")
            f.write(f"<!-- URL: Unknown -->\n")
            f.write(str(soup))

        debug_info.append(f"HTML sample saved to: {filename}")

    except Exception as e:
        debug_info.append(f"Failed to save HTML sample: {str(e)}")


def cleanup_debug_files(max_files=10):
    """Clean up old debug files, keeping only the most recent ones"""
    try:
        debug_dir = 'debug'
        if not os.path.exists(debug_dir):
            return

        # Get all HTML files in debug directory
        html_files = [f for f in os.listdir(debug_dir) if f.endswith('.html')]

        if len(html_files) > max_files:
            # Sort by modification time (oldest first)
            html_files.sort(key=lambda x: os.path.getmtime(
                os.path.join(debug_dir, x)))

            # Remove oldest files
            files_to_remove = html_files[:-max_files]
            for file in files_to_remove:
                try:
                    os.remove(os.path.join(debug_dir, file))
                except:
                    pass  # Ignore errors when removing files

    except Exception as e:
        # Ignore cleanup errors
        pass


def extract_key_elements(soup, debug_info):
    """Extract key page elements for debugging"""
    debug_info.append("\n=== KEY PAGE ELEMENTS ===")

    # Look for title elements
    title_elem = soup.find('title')
    if title_elem:
        debug_info.append(
            f"Page title: {title_elem.get_text(strip=True)[:100]}...")

    # Look for meta description
    meta_desc = soup.find('meta', {'name': 'description'})
    if meta_desc:
        debug_info.append(
            f"Meta description: {meta_desc.get('content', '')[:100]}...")

    # Look for any image-related meta tags
    meta_images = soup.find_all(
        'meta', {'property': lambda x: x and 'image' in x})
    if meta_images:
        debug_info.append(f"Found {len(meta_images)} image-related meta tags:")
        for meta in meta_images:
            debug_info.append(
                f"  - {meta.get('property')}: {meta.get('content', '')[:100]}...")

    # Look for Open Graph images
    og_images = soup.find_all('meta', {'property': 'og:image'})
    if og_images:
        debug_info.append(f"Found {len(og_images)} Open Graph images:")
        for og in og_images:
            debug_info.append(f"  - {og.get('content', '')[:100]}...")

    # Look for any script tags with image data
    scripts_with_images = []
    for script in soup.find_all('script'):
        if script.string and ('image' in script.string.lower() or 'img' in script.string.lower()):
            scripts_with_images.append(script)

    if scripts_with_images:
        debug_info.append(
            f"Found {len(scripts_with_images)} script tags that might contain image data")
        for i, script in enumerate(scripts_with_images[:3]):  # Show first 3
            script_content = script.string[:200] if script.string else ''
            debug_info.append(f"  Script {i+1}: {script_content}...")

    debug_info.append("=== END KEY ELEMENTS ===\n")


def analyze_page_structure(soup, debug_info):
    """Analyze the page structure to help with debugging"""
    debug_info.append("\n=== PAGE STRUCTURE ANALYSIS ===")

    # Check for common eBay page elements
    debug_info.append(f"Total <img> tags found: {len(soup.find_all('img'))}")
    debug_info.append(f"Total <div> tags found: {len(soup.find_all('div'))}")

    # Look for specific eBay classes
    ebay_classes = [
        'x-media-gallery', 'vi-media-gallery', 'x-item-title', 'vi-title',
        'x-item-description', 'vi-item-description', 'gallery', 'carousel'
    ]

    for class_name in ebay_classes:
        elements = soup.find_all(class_=lambda x: x and class_name in x)
        if elements:
            debug_info.append(
                f"Found {len(elements)} elements with class containing '{class_name}'")
            for elem in elements[:3]:  # Show first 3
                debug_info.append(f"  - {elem.name}.{elem.get('class', [])}")

    # Check for data attributes
    data_attrs = ['data-src', 'data-lazy-img', 'data-testid']
    for attr in data_attrs:
        elements = soup.find_all(attrs={attr: True})
        if elements:
            debug_info.append(f"Found {len(elements)} elements with {attr}")

    # Look for any image URLs in the page source
    page_text = str(soup)
    img_patterns = [
        r'https?://[^"\s]+\.(?:jpg|jpeg|png|webp|gif)',
        r'https?://[^"\s]+ebay[^"\s]+\.(?:jpg|jpeg|png|webp|gif)',
        r'https?://i\.ebayimg\.com[^"\s]*',
        r'https?://thumbs\.ebaystatic\.com[^"\s]*'
    ]

    for pattern in img_patterns:
        matches = re.findall(pattern, page_text)
        if matches:
            debug_info.append(
                f"Found {len(matches)} potential image URLs with pattern: {pattern[:50]}...")
            for match in matches[:5]:  # Show first 5
                debug_info.append(f"  - {match}")

    debug_info.append("=== END PAGE ANALYSIS ===\n")


def scrape_ebay_product(url, max_retries=3):
    """Scrape eBay product page for images, name, and description with retry mechanism"""
    debug_info = []  # Collect debug information

    for attempt in range(max_retries):
        try:
            debug_info.append(f"Attempt {attempt + 1} of {max_retries}")

            debug_info.append(f"Fetching URL: {url}")

            # Use the new anti-detection request system
            response, error = make_request_with_advanced_anti_detection(
                url, max_retries=1)

            if error:
                debug_info.append(f"Request failed: {error}")
                if attempt < max_retries - 1:
                    delay = exponential_backoff_delay(attempt)
                    debug_info.append(
                        f"Waiting {delay:.2f} seconds before retry...")
                    continue
                else:
                    return None, f"Failed to fetch page after {max_retries} attempts: {error}"

            debug_info.append(f"Response status: {response.status_code}")
            debug_info.append(f"Content length: {len(response.content)} bytes")

            # Check if we got blocked by eBay
            if "Pardon our interruption" in response.text or "Access Denied" in response.text:
                debug_info.append(
                    f"WARNING: eBay is blocking access with anti-bot protection (attempt {attempt + 1})")
                if attempt < max_retries - 1:
                    delay = exponential_backoff_delay(attempt)
                    debug_info.append(
                        f"Waiting {delay:.2f} seconds before retry...")
                    continue
                else:
                    debug_info.append(
                        "All retry attempts failed due to blocking")
                    return None, "eBay is currently blocking access after multiple attempts. Please wait a few minutes and try again, or try with a different product URL."

            soup = BeautifulSoup(response.content, 'html5lib')
            debug_info.append(f"Parsed HTML with BeautifulSoup")

            # Analyze page structure for debugging
            analyze_page_structure(soup, debug_info)
            extract_key_elements(soup, debug_info)

            # Extract product name
            product_name = ""
            name_selectors = [
                'h1.x-item-title__mainTitle span',
                'h1.x-item-title__mainTitle',
                'h1[data-testid="x-item-title__mainTitle"]',
                'h1.vi-title',
                'h1.vi-title h1',
                'h1[class*="title"]',
                'h1'
            ]

            for selector in name_selectors:
                name_elem = soup.select_one(selector)
                if name_elem:
                    product_name = name_elem.get_text(strip=True)
                    if product_name:
                        debug_info.append(
                            f"Found product name with selector: {selector}")
                        break

            # Extract product description
            product_description = ""
            desc_selectors = [
                'div.x-item-description__content',
                'div.vi-item-description',
                'div[class*="description"]',
                'div[class*="desc"]',
                'div.vi-item-description__content'
            ]

            for selector in desc_selectors:
                desc_elem = soup.select_one(selector)
                if desc_elem:
                    product_description = desc_elem.get_text(strip=True)
                    if product_description:
                        debug_info.append(
                            f"Found product description with selector: {selector}")
                        break

            # Extract images with more flexible approach
            image_urls = []

            # Method 1: Look for main gallery images
            image_selectors = [
                'div.x-media-gallery__carousel img[data-testid="carousel-image"]',
                'div.x-media-gallery__carousel img',
                'div.vi-media-gallery__carousel img',
                'div.vi-media-gallery img',
                'div[class*="gallery"] img[class*="carousel"]',
                'div[class*="gallery"] img',
                'div.vi-main-img-gallery img',
                'div.vi-main-img-gallery img.vi-main-img',
                'div.x-media-gallery img',
                'div.vi-media-gallery img'
            ]

            debug_info.append("Searching for images with selectors...")
            for selector in image_selectors:
                images = soup.select(selector)
                if images:
                    debug_info.append(
                        f"Found {len(images)} images with selector: {selector}")
                    processed_urls = set()
                    for img in images:
                        if len(image_urls) >= 5:  # Allow up to 5 images
                            break

                        src = img.get('src') or img.get(
                            'data-src') or img.get('data-lazy-img')
                        if src and src not in processed_urls:
                            processed_urls.add(src)
                            debug_info.append(f"Found image URL: {src}")

                            # Convert thumbnail URLs to higher resolution when possible
                            if 's-l64' in src:
                                src = src.replace('s-l64', 's-l1600')
                            elif 's-l96' in src:
                                src = src.replace('s-l96', 's-l1600')
                            elif 's-l140' in src:
                                src = src.replace('s-l140', 's-l1600')
                            elif 's-l300' in src:
                                src = src.replace('s-l300', 's-l1600')
                            elif 's-l500' in src:
                                src = src.replace('s-l500', 's-l1600')
                            elif 's-l800' in src:
                                src = src.replace('s-l800', 's-l1600')

                            # Accept any valid eBay image URL
                            if is_valid_ebay_image_url_with_debug(src, debug_info):
                                image_urls.append(src)
                            else:
                                debug_info.append(
                                    f"Rejected invalid image: {src}")

                    if image_urls:
                        break

            # Method 2: If no images found, look for any image URLs in the page
            if not image_urls:
                debug_info.append(
                    "No images found with selectors, trying broader search...")
                img_tags = soup.find_all('img')
                processed_urls = set()

                for img in img_tags:
                    if len(image_urls) >= 5:  # Allow up to 5 images
                        break

                    src = img.get('src') or img.get(
                        'data-src') or img.get('data-lazy-img')
                    if src and src not in processed_urls and 'ebay' in src.lower():
                        processed_urls.add(src)
                        debug_info.append(
                            f"Found eBay image in broader search: {src}")

                        # Convert to higher resolution when possible
                        if 's-l' in src:
                            src = re.sub(r's-l\d+', 's-l1600', src)

                        if is_valid_ebay_image_url_with_debug(src, debug_info):
                            image_urls.append(src)
                        else:
                            debug_info.append(
                                f"Rejected invalid image from broader search: {src}")

            # Method 3: Look for image URLs in JavaScript data or meta tags
            if not image_urls:
                debug_info.append(
                    "No images found in img tags, checking for JavaScript data...")
                # Look for image URLs in script tags or data attributes
                scripts = soup.find_all('script')
                for script in scripts:
                    if script.string:
                        # Look for image URLs in JavaScript
                        img_pattern = r'https?://[^"\s]+\.(?:jpg|jpeg|png|webp|gif)'
                        matches = re.findall(img_pattern, script.string)
                        for match in matches:
                            if 'ebay' in match.lower() and len(image_urls) < 5:
                                if is_valid_ebay_image_url_with_debug(match, debug_info):
                                    image_urls.append(match)
                                else:
                                    debug_info.append(
                                        f"Rejected invalid image from JavaScript: {match}")

            # Method 4: Look for background images and CSS images
            if not image_urls:
                debug_info.append(
                    "No images found in JavaScript, checking for CSS/background images...")
                # Look for background-image in style attributes
                style_elements = soup.find_all(attrs={'style': True})
                for elem in style_elements:
                    style = elem.get('style', '')
                    if 'background-image' in style:
                        # Extract URL from background-image: url(...)
                        bg_pattern = r'url\(["\']?([^"\')\s]+)["\']?\)'
                        bg_matches = re.findall(bg_pattern, style)
                        for match in bg_matches:
                            if 'ebay' in match.lower() and len(image_urls) < 5:
                                if is_valid_ebay_image_url_with_debug(match, debug_info):
                                    image_urls.append(match)
                                else:
                                    debug_info.append(
                                        f"Rejected invalid background image: {match}")

            # Method 5: Look for data attributes that might contain image URLs
            if not image_urls:
                debug_info.append(
                    "No background images found, checking for data attributes...")
                # Look for various data attributes that might contain image URLs
                data_attrs = ['data-img', 'data-image',
                              'data-srcset', 'data-original']
                for attr in data_attrs:
                    elements = soup.find_all(attrs={attr: True})
                    for elem in elements:
                        if len(image_urls) >= 5:
                            break
                        value = elem.get(attr)
                        if value and 'ebay' in value.lower():
                            if is_valid_ebay_image_url_with_debug(value, debug_info):
                                image_urls.append(value)
                            else:
                                debug_info.append(
                                    f"Rejected invalid image in {attr}: {value}")

            # Method 6: Look for srcset attributes (responsive images)
            if not image_urls:
                debug_info.append(
                    "No data attributes found, checking for srcset...")
                srcset_elements = soup.find_all(attrs={'srcset': True})
                for elem in srcset_elements:
                    if len(image_urls) >= 5:
                        break
                    srcset = elem.get('srcset', '')
                    # Parse srcset format: "url1.jpg 1x, url2.jpg 2x"
                    srcset_urls = re.findall(r'([^\s,]+)', srcset)
                    for url in srcset_urls:
                        if 'ebay' in url.lower() and len(image_urls) < 5:
                            if is_valid_ebay_image_url_with_debug(url, debug_info):
                                image_urls.append(url)
                            else:
                                debug_info.append(
                                    f"Rejected invalid image in srcset: {url}")

            # Method 7: Look for any remaining image URLs in the entire page
            if not image_urls:
                debug_info.append(
                    "No images found with any method, doing final page scan...")
                page_text = str(soup)
                # Look for any eBay image URLs that might have been missed
                ebay_img_patterns = [
                    r'https?://i\.ebayimg\.com[^"\s\'>]+\.(?:jpg|jpeg|png|webp|gif)',
                    r'https?://thumbs\.ebaystatic\.com[^"\s\'>]+\.(?:jpg|jpeg|png|webp|gif)',
                    r'https?://thumbs\.ebay\.com[^"\s\'>]+\.(?:jpg|jpeg|png|webp|gif)'
                ]

                for pattern in ebay_img_patterns:
                    matches = re.findall(pattern, page_text)
                    for match in matches:
                        if len(image_urls) >= 5:
                            break
                        if is_valid_ebay_image_url_with_debug(match, debug_info):
                            image_urls.append(match)
                        else:
                            debug_info.append(
                                f"Rejected invalid image in final scan: {match}")

            # Remove duplicates while preserving order
            unique_images = []
            seen_urls = set()
            for url in image_urls:
                # Normalize URL for deduplication (remove size parameters)
                base_url = re.sub(r's-l\d+', 's-l1600', url)
                if base_url not in seen_urls:
                    seen_urls.add(base_url)
                    unique_images.append(url)

            image_urls = unique_images
            debug_info.append(f"Final image count: {len(image_urls)}")

            if not image_urls:
                debug_info.append(
                    "ERROR: No valid images found after all search methods")
                # Save HTML sample for debugging
                save_html_sample(soup, debug_info)
                if attempt < max_retries - 1:
                    debug_info.append(
                        f"No images found on attempt {attempt + 1}, retrying...")
                    continue
                else:
                    return None, "No images found on the eBay product page after multiple attempts. Please check if the page has images or try a different product."

            # Success! Return the results
            return {
                'images': image_urls,
                'name': product_name,
                'description': product_description,
                'url': url,
                'debug_info': '\n'.join(debug_info)
            }, None

        except Exception as e:
            debug_info.append(f"ERROR on attempt {attempt + 1}: {str(e)}")
            if attempt < max_retries - 1:
                debug_info.append(f"Retrying after error...")
                continue
            else:
                return None, f"Error scraping eBay product after {max_retries} attempts: {str(e)}"

    return None, f"Failed to scrape eBay product after {max_retries} attempts"


def download_image(url, filename):
    """Download a single image from URL"""
    try:
        # Validate that this is a proper eBay image URL before downloading
        if not is_valid_ebay_image_url(url):
            return False, f"Invalid eBay image URL format: {url}"

        # Use anti-detection system for image downloads
        response, error = make_request_with_advanced_anti_detection(
            url, max_retries=2)

        if error:
            return False, f"Failed to download image: {error}"

        # Determine file extension from URL or content type
        content_type = response.headers.get('content-type', '')
        if 'jpeg' in content_type or 'jpg' in content_type:
            extension = '.jpg'
        elif 'png' in content_type:
            extension = '.png'
        elif 'webp' in content_type:
            extension = '.webp'
        elif 'gif' in content_type:
            extension = '.gif'
        else:
            # Default to PNG if we can't determine
            extension = '.png'

        # Save with appropriate extension
        filepath = os.path.join(
            app.config['UPLOAD_FOLDER'], f"{filename}{extension}")
        with open(filepath, 'wb') as f:
            f.write(response.content)

        return True, filepath
    except Exception as e:
        return False, str(e)


def process_downloads():
    """Background thread to process downloads"""
    while True:
        try:
            task = download_queue.get(timeout=1)
            if task is None:
                break

            job_id, urls, product_info = task
            download_status[job_id] = {
                'status': 'processing',
                'total': len(urls),
                'completed': 0,
                'failed': 0,
                'files': [],
                'product_info': product_info
            }

            for i, url in enumerate(urls):
                try:
                    # Extract filename from URL or use index
                    parsed_url = urlparse(url)
                    filename = f"ebay_image_{job_id}_{i+1}"

                    success, result = download_image(url, filename)

                    if success:
                        download_status[job_id]['completed'] += 1
                        download_status[job_id]['files'].append(result)
                    else:
                        download_status[job_id]['failed'] += 1

                except Exception as e:
                    download_status[job_id]['failed'] += 1

                download_status[job_id]['progress'] = (i + 1) / len(urls) * 100

            download_status[job_id]['status'] = 'completed'
            download_queue.task_done()

        except queue.Empty:
            continue


# Start background download thread
download_thread = threading.Thread(target=process_downloads, daemon=True)
download_thread.start()


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/clear-debug', methods=['POST'])
def clear_debug_folder():
    """Clear all debug HTML files"""
    try:
        debug_dir = 'debug'
        if os.path.exists(debug_dir):
            for file in os.listdir(debug_dir):
                if file.endswith('.html'):
                    os.remove(os.path.join(debug_dir, file))
        return jsonify({'success': True, 'message': 'Debug folder cleared'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/cleanup-chrome', methods=['POST'])
def cleanup_chrome_drivers_route():
    """Clean up Chrome drivers to prevent memory leaks"""
    try:
        cleanup_chrome_drivers()
        return jsonify({'success': True, 'message': 'Chrome drivers cleaned up'})
    except Exception as e:
        return jsonify({'error': f'Failed to cleanup Chrome drivers: {str(e)}'}), 500


@app.route('/check-chromedriver-version', methods=['GET'])
def check_chromedriver_version():
    """Check ChromeDriver and Chrome browser versions for compatibility"""
    try:
        import platform
        import subprocess
        import winreg
        
        version_info = {
            'chrome_version': None,
            'chromedriver_version': None,
            'compatible': False
        }
        
        # Get Chrome browser version
        try:
            if platform.system() == "Windows":
                # Windows registry method
                if winreg:
                    try:
                        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, 
                                           r"Software\Google\Chrome\BLBeacon")
                        chrome_version, _ = winreg.QueryValueEx(key, "version")
                        version_info['chrome_version'] = chrome_version
                    except Exception as e:
                        print(f"Error reading Chrome version from registry: {e}")
                        # Fallback to command line method
                        try:
                            process = subprocess.Popen(
                                ["chrome", "--version"],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE
                            )
                            output, _ = process.communicate()
                            version_info['chrome_version'] = output.decode().strip().split()[-1]
                        except Exception:
                            pass
                else:
                    # Fallback to command line method
                    try:
                        process = subprocess.Popen(
                            ["chrome", "--version"],
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE
                        )
                        output, _ = process.communicate()
                        version_info['chrome_version'] = output.decode().strip().split()[-1]
                    except Exception:
                        pass
            elif platform.system() == "Darwin":  # macOS
                # macOS method
                process = subprocess.Popen(
                    ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--version"],
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE
                )
                output, _ = process.communicate()
                version_info['chrome_version'] = output.decode().strip().split()[-1]
            else:  # Linux
                # Linux method
                process = subprocess.Popen(
                    ["google-chrome", "--version"],
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE
                )
                output, _ = process.communicate()
                version_info['chrome_version'] = output.decode().strip().split()[-1]
        except Exception as e:
            print(f"Error getting Chrome version: {e}")
        
        # Get ChromeDriver version
        try:
            # Check if chromedriver exists in current directory or PATH
            chromedriver_paths = [
                "./chromedriver/chromedriver.exe" if platform.system() == "Windows" else "./chromedriver/chromedriver",
                "chromedriver.exe" if platform.system() == "Windows" else "chromedriver"
            ]
            
            chromedriver_version = None
            for path in chromedriver_paths:
                try:
                    result = subprocess.run(
                        [path, "--version"],
                        capture_output=True, text=True, timeout=10
                    )
                    if result.returncode == 0:
                        chromedriver_version = result.stdout.strip().split()[1]
                        break
                except Exception:
                    continue
            
            version_info['chromedriver_version'] = chromedriver_version
        except Exception as e:
            print(f"Error getting ChromeDriver version: {e}")
        
        # Check compatibility (major version numbers should match)
        if version_info['chrome_version'] and version_info['chromedriver_version']:
            chrome_major = version_info['chrome_version'].split('.')[0]
            driver_major = version_info['chromedriver_version'].split('.')[0]
            version_info['compatible'] = chrome_major == driver_major
        
        return jsonify({
            'success': True,
            'version_info': version_info
        })
        
    except Exception as e:
        return jsonify({'error': f'Failed to check ChromeDriver version: {str(e)}'}), 500


@app.route('/update-chromedriver', methods=['POST'])
def update_chromedriver():
    """Update ChromeDriver to match Chrome browser version"""
    try:
        import platform
        import requests
        import zipfile
        from pathlib import Path
        
        # Get Chrome version
        chrome_version = None
        try:
            if platform.system() == "Windows":
                if winreg:
                    try:
                        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, 
                                           r"Software\Google\Chrome\BLBeacon")
                        chrome_version, _ = winreg.QueryValueEx(key, "version")
                    except Exception as e:
                        print(f"Error reading Chrome version from registry: {e}")
                        # Fallback to command line method
                        try:
                            process = subprocess.Popen(
                                ["chrome", "--version"],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE
                            )
                            output, _ = process.communicate()
                            chrome_version = output.decode().strip().split()[-1]
                        except Exception:
                            pass
                else:
                    # Fallback to command line method
                    try:
                        process = subprocess.Popen(
                            ["chrome", "--version"],
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE
                        )
                        output, _ = process.communicate()
                        chrome_version = output.decode().strip().split()[-1]
                    except Exception:
                        pass
            elif platform.system() == "Darwin":  # macOS
                process = subprocess.Popen(
                    ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--version"],
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE
                )
                output, _ = process.communicate()
                chrome_version = output.decode().strip().split()[-1]
            else:  # Linux
                process = subprocess.Popen(
                    ["google-chrome", "--version"],
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE
                )
                output, _ = process.communicate()
                chrome_version = output.decode().strip().split()[-1]
        except Exception as e:
            return jsonify({'error': f'Could not determine Chrome version: {str(e)}'}), 400
        
        if not chrome_version:
            return jsonify({'error': 'Chrome browser not found or version cannot be determined'}), 400
        
        # Get ChromeDriver version for this Chrome version
        major_version = chrome_version.split('.')[0]
        chromedriver_url = "https://chromedriver.storage.googleapis.com"
        
        try:
            response = requests.get(f"{chromedriver_url}/LATEST_RELEASE_{major_version}")
            if response.status_code != 200:
                return jsonify({'error': f'Could not get ChromeDriver version for Chrome {major_version}'}), 400
            
            chromedriver_version = response.text.strip()
            download_url = f"{chromedriver_url}/{chromedriver_version}/chromedriver_"
            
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
        except Exception as e:
            return jsonify({'error': f'Error getting ChromeDriver download URL: {str(e)}'}), 400
        
        # Download and extract ChromeDriver
        try:
            # Create chromedriver directory
            chromedriver_dir = Path.cwd() / "chromedriver"
            chromedriver_dir.mkdir(exist_ok=True)
            
            # Download ChromeDriver
            response = requests.get(download_url, stream=True)
            response.raise_for_status()
            
            zip_path = chromedriver_dir / "chromedriver.zip"
            with open(zip_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            # Extract the zip file
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(chromedriver_dir)
            
            # Remove the zip file
            zip_path.unlink()
            
            # Make executable on Unix systems
            if platform.system() != "Windows":
                chromedriver_path = chromedriver_dir / "chromedriver"
                os.chmod(chromedriver_path, 0o755)
            
            return jsonify({
                'success': True,
                'message': f'ChromeDriver updated to version {chromedriver_version}',
                'version': chromedriver_version
            })
            
        except Exception as e:
            return jsonify({'error': f'Error downloading/extracting ChromeDriver: {str(e)}'}), 500
        
    except Exception as e:
        return jsonify({'error': f'Failed to update ChromeDriver: {str(e)}'}), 500


@app.route('/scrape-ebay', methods=['POST'])
def scrape_ebay_product_route():
    """Route to scrape eBay product page"""
    try:
        data = request.get_json()
        if not data or 'product_url' not in data:
            return jsonify({'error': 'URL is required'}), 400

        url = data['product_url'].strip()
        if not url:
            return jsonify({'error': 'URL cannot be empty'}), 400

        if not is_ebay_product_url(url):
            return jsonify({'error': 'Please provide a valid eBay product URL'}), 400

        # Clear existing images before scraping
        clear_existing_images()

        # Scrape the product
        result, error = scrape_ebay_product(url)

        if error:
            return jsonify({'error': error}), 400

        if not result or 'images' not in result:
            return jsonify({'error': 'Failed to extract product information'}), 400

        # Store the result for download
        job_id = int(time.time())
        download_status[job_id] = {
            'status': 'ready',
            'images': result['images'],
            'name': result.get('name', 'Unknown Product'),
            'description': result.get('description', ''),
            'url': url,
            'debug_info': result.get('debug_info', ''),
            'progress': 0,
            'total': len(result['images'])
        }

        return jsonify({
            'success': True,
            'job_id': job_id,
            'message': f'Found {len(result["images"])} images for "{result.get("name", "Unknown Product")}"',
            'images': result['images'],
            'name': result.get('name', 'Unknown Product'),
            'description': result.get('description', ''),
            'debug_info': result.get('debug_info', '')
        })

    except Exception as e:
        return jsonify({'error': f'Unexpected error: {str(e)}'}), 500


@app.route('/download', methods=['POST'])
def start_download():
    data = request.get_json()
    urls = data.get('urls', [])
    product_info = data.get('product_info', {})

    if not urls:
        return jsonify({'error': 'No URLs provided'}), 400

    # Clear existing images before starting new download
    cleared_count = clear_existing_images()

    # Validate all URLs before adding to download queue
    valid_urls = []
    invalid_urls = []

    for url in urls:
        if is_valid_ebay_image_url(url):
            valid_urls.append(url)
        else:
            invalid_urls.append(url)

    if not valid_urls:
        return jsonify({'error': 'No valid eBay image URLs provided. URLs must be from eBay domains (i.ebayimg.com, thumbs.ebaystatic.com, etc.) and have valid image extensions (.jpg, .png, .webp, .gif)'}), 400

    if invalid_urls:
        print(
            f"Warning: Filtered out {len(invalid_urls)} invalid URLs: {invalid_urls}")

    # Generate job ID
    job_id = int(time.time())

    # Add only valid URLs to download queue
    download_queue.put((job_id, valid_urls, product_info))

    return jsonify({
        'job_id': job_id,
        'valid_urls_count': len(valid_urls),
        'filtered_urls_count': len(invalid_urls),
        'cleared_existing_count': cleared_count,
        'message': f'Cleared {cleared_count} existing images and starting download of {len(valid_urls)} valid images'
    })


@app.route('/status/<int:job_id>')
def get_status(job_id):
    if job_id not in download_status:
        return jsonify({'error': 'Job not found'}), 404

    return jsonify(download_status[job_id])


@app.route('/download-image/<int:job_id>/<int:image_index>')
def download_single_image(job_id, image_index):
    if job_id not in download_status or download_status[job_id]['status'] != 'completed':
        return jsonify({'error': 'Job not completed or not found'}), 404

    if image_index < 0 or image_index >= len(download_status[job_id]['files']):
        return jsonify({'error': 'Image index out of range'}), 404

    file_path = download_status[job_id]['files'][image_index]
    if not os.path.exists(file_path):
        return jsonify({'error': 'Image file not found'}), 404

    filename = os.path.basename(file_path)
    return send_file(file_path, as_attachment=True, download_name=filename)


@app.route('/download-all/<int:job_id>')
def download_all_images(job_id):
    if job_id not in download_status or download_status[job_id]['status'] != 'completed':
        return jsonify({'error': 'Job not completed or not found'}), 404

    # Create ZIP file for all images
    zip_filename = f"ebay_images_{job_id}.zip"
    zip_path = os.path.join(app.config['UPLOAD_FOLDER'], zip_filename)

    with zipfile.ZipFile(zip_path, 'w') as zipf:
        for file_path in download_status[job_id]['files']:
            if os.path.exists(file_path):
                zipf.write(file_path, os.path.basename(file_path))

    return send_file(zip_path, as_attachment=True, download_name=zip_filename)


@app.route('/delete-image/<int:job_id>/<int:image_index>', methods=['DELETE'])
def delete_single_image(job_id, image_index):
    """Delete a single image from a job and remove the file from disk"""
    try:
        if job_id not in download_status:
            return jsonify({'error': 'Job not found'}), 404

        job_data = download_status[job_id]

        if image_index < 0 or image_index >= len(job_data['files']):
            return jsonify({'error': 'Image index out of range'}), 404

        # Get the file path
        file_path = job_data['files'][image_index]

        # Remove the file from disk if it exists
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
                print(f"Deleted file: {file_path}")
            except Exception as e:
                print(f"Error deleting file {file_path}: {e}")
                return jsonify({'error': f'Failed to delete file: {str(e)}'}), 500

        # Remove the file from the job data
        deleted_file = job_data['files'].pop(image_index)

        # Update counts
        if job_data['completed'] > 0:
            job_data['completed'] -= 1

        # Update progress
        total_files = len(job_data['files'])
        if total_files > 0:
            job_data['progress'] = (
                job_data['completed'] + job_data['failed']) / total_files * 100
        else:
            job_data['progress'] = 0

        return jsonify({
            'success': True,
            'message': 'Image deleted successfully',
            'remaining_images': len(job_data['files']),
            'completed': job_data['completed'],
            'failed': job_data['failed']
        })

    except Exception as e:
        return jsonify({'error': f'Failed to delete image: {str(e)}'}), 500


@app.route('/clear-downloads', methods=['POST'])
def clear_downloads_folder():
    """Clear all files in the downloads folder"""
    try:
        upload_folder = app.config['UPLOAD_FOLDER']
        cleared_count = 0

        if os.path.exists(upload_folder):
            for filename in os.listdir(upload_folder):
                file_path = os.path.join(upload_folder, filename)
                try:
                    if os.path.isfile(file_path):
                        os.remove(file_path)
                        cleared_count += 1
                        print(f"Cleared file: {file_path}")
                except Exception as e:
                    print(f"Error clearing file {file_path}: {e}")

        # Clear all download statuses
        download_status.clear()

        return jsonify({
            'success': True,
            'message': f'Cleared {cleared_count} files from downloads folder',
            'cleared_count': cleared_count
        })

    except Exception as e:
        return jsonify({'error': f'Failed to clear downloads: {str(e)}'}), 500


def clear_existing_images():
    """Clear existing images from downloads folder before new download"""
    try:
        upload_folder = app.config['UPLOAD_FOLDER']
        cleared_count = 0

        if os.path.exists(upload_folder):
            for filename in os.listdir(upload_folder):
                file_path = os.path.join(upload_folder, filename)
                try:
                    if os.path.isfile(file_path):
                        os.remove(file_path)
                        cleared_count += 1
                        print(f"Cleared existing file: {file_path}")
                except Exception as e:
                    print(f"Error clearing existing file {file_path}: {e}")

        print(f"Cleared {cleared_count} existing files before new download")
        return cleared_count

    except Exception as e:
        print(f"Error clearing existing images: {e}")
        return 0


# WordPress/WooCommerce Integration Functions
def get_wordpress_auth_headers():
    """Generate authentication headers for WordPress API (media uploads)"""
    username = WORDPRESS_CONFIG['username']
    application_password = WORDPRESS_CONFIG['application_password']

    # Create Basic Auth header
    credentials = f"{username}:{application_password}"
    encoded_credentials = base64.b64encode(credentials.encode()).decode()

    return {
        'Authorization': f'Basic {encoded_credentials}',
        'Content-Type': 'application/json'
    }


def get_woocommerce_auth_headers():
    """Generate authentication headers for WooCommerce API (product search)"""
    consumer_key = WORDPRESS_CONFIG['consumer_key']
    consumer_secret = WORDPRESS_CONFIG['consumer_secret']

    # Create Basic Auth header
    credentials = f"{consumer_key}:{consumer_secret}"
    encoded_credentials = base64.b64encode(credentials.encode()).decode()

    return {
        'Authorization': f'Basic {encoded_credentials}',
        'Content-Type': 'application/json'
    }


def search_woocommerce_products(search_term):
    """Search for WooCommerce products by name or SKU"""
    try:
        headers = get_woocommerce_auth_headers()
        site_url = WORDPRESS_CONFIG['site_url']
        print(f"Searching WooCommerce products for term: '{search_term}'")
        print(f"Site URL: {site_url}")
        print(f"Headers: {headers}")

        # Search by name using WooCommerce API
        if WORDPRESS_CONFIG['search_by_name']:
            print("Searching by name...")
            name_url = f"{site_url}/wp-json/wc/v3/products"
            name_params = {'search': search_term, 'per_page': 10}
            print(f"Name search URL: {name_url}")
            print(f"Name search params: {name_params}")

            name_response = requests.get(
                name_url, headers=headers, params=name_params)
            print(f"Name search response status: {name_response.status_code}")
            print(
                f"Name search response headers: {dict(name_response.headers)}")

            if name_response.status_code == 200:
                name_products = name_response.json()
                print(
                    f"Name search products found: {len(name_products) if name_products else 0}")
                if name_products:
                    return name_products
            else:
                print(f"Name search failed: {name_response.text}")

        # Search by SKU using WooCommerce API
        if WORDPRESS_CONFIG['search_by_sku']:
            print("Searching by SKU...")
            sku_url = f"{site_url}/wp-json/wc/v3/products"
            sku_params = {'sku': search_term, 'per_page': 10}
            print(f"SKU search URL: {sku_url}")
            print(f"SKU search params: {sku_params}")

            sku_response = requests.get(
                sku_url, headers=headers, params=sku_params)
            print(f"SKU search response status: {sku_response.status_code}")
            print(f"SKU search response headers: {dict(sku_response.headers)}")

            if sku_response.status_code == 200:
                sku_products = sku_response.json()
                print(
                    f"SKU search products found: {len(sku_products) if sku_products else 0}")
                if sku_products:
                    return sku_products
            else:
                print(f"SKU search failed: {sku_response.text}")

        print("No products found")
        return []
    except Exception as e:
        print(f"Error searching products: {e}")
        import traceback
        traceback.print_exc()
        return []


def get_image_details(image_id):
    """Get image details from WordPress media library"""
    try:
        headers = get_wordpress_auth_headers()
        site_url = WORDPRESS_CONFIG['site_url']

        # Get image details from WordPress
        media_url = f"{site_url}/wp-json/wp/v2/media/{image_id}"
        response = requests.get(media_url, headers=headers)

        if response.status_code == 200:
            media_data = response.json()
            return {
                'id': image_id,
                'src': media_data['source_url'],
                'name': media_data.get('title', {}).get('rendered', 'Product Image'),
                'alt': media_data.get('alt_text', 'Product Image')
            }
        else:
            print(
                f"Failed to get image details for ID {image_id}: {response.status_code}")
            return None

    except Exception as e:
        print(f"Error getting image details: {e}")
        return None


def upload_image_to_wordpress(image_path, product_name, image_number, product_description=None):
    """Upload image to WordPress media library"""
    try:
        headers = get_wordpress_auth_headers()
        site_url = WORDPRESS_CONFIG['site_url']

        # Generate image name based on config
        if WORDPRESS_CONFIG['image_naming'] == 'product_name':
            image_name = f"{product_name}_image_{image_number + 1}"
        elif WORDPRESS_CONFIG['image_naming'] == 'custom':
            image_name = WORDPRESS_CONFIG['custom_name_format'].format(
                product_name=product_name,
                image_number=image_number + 1
            )
        else:
            image_name = os.path.basename(image_path)

        # Read image file
        with open(image_path, 'rb') as f:
            image_data = f.read()

        # Upload to WordPress media library
        media_url = f"{site_url}/wp-json/wp/v2/media"

        files = {
            'file': (f"{image_name}.png", image_data, 'image/png')
        }

        # Remove Content-Type header for file upload
        upload_headers = get_wordpress_auth_headers()
        upload_headers.pop('Content-Type', None)

        # Add alt text and title data
        data = {
            'title': image_name,
            'alt_text': product_name,  # Use product name as alt text
        }

        # Use product description for caption if provided, otherwise use default
        if product_description:
            data['caption'] = product_description
        else:
            data['caption'] = f'Product image for {product_name}'

        print(f"Setting alt text for image: '{product_name}'")
        if product_description:
            print(f"Setting caption: '{product_description[:50]}...'")

        response = requests.post(
            media_url, headers=upload_headers, files=files, data=data)

        if response.status_code in [201, 200]:
            media_data = response.json()
            return True, media_data['id'], media_data['source_url']
        else:
            return False, None, response.text

    except Exception as e:
        print(f"Error uploading image: {e}")
        return False, None, str(e)


def update_product_images(product_id, image_ids, main_image_index, gallery_indices, product_description=None):
    """Update WooCommerce product with new images and description"""
    try:
        headers = get_woocommerce_auth_headers()
        site_url = WORDPRESS_CONFIG['site_url']

        # Build images array for WooCommerce
        images = []

        # Add main product image first
        if main_image_index < len(image_ids):
            main_image_id = image_ids[main_image_index]
            # Get image details from WordPress
            image_details = get_image_details(main_image_id)
            if image_details:
                images.append(image_details)

        # Add gallery images
        for i in gallery_indices:
            if i < len(image_ids) and i != main_image_index:
                image_id = image_ids[i]
                image_details = get_image_details(image_id)
                if image_details:
                    images.append(image_details)

        if not images:
            return False, "No valid images to attach"

        update_data = {
            'images': images
        }

        # Add description update if provided
        if product_description:
            update_data['description'] = product_description
            print(
                f"Updating product description: '{product_description[:50]}...'")

        print(f"Updating product {product_id} with {len(images)} images")
        print(f"Image IDs: {image_ids}")
        print(f"Main image index: {main_image_index}")
        print(f"Gallery indices: {gallery_indices}")

        # Update WooCommerce product
        product_url = f"{site_url}/wp-json/wc/v3/products/{product_id}"
        response = requests.put(product_url, headers=headers, json=update_data)

        if response.status_code in [200, 201]:
            print(f"Product updated successfully: {response.status_code}")
            return True, response.json()
        else:
            print(f"Failed to update product: {response.status_code}")
            print(f"Response: {response.text}")
            return False, response.text

    except Exception as e:
        print(f"Error updating product: {e}")
        return False, str(e)


@app.route('/search-products', methods=['POST'])
def search_products():
    """Search for WooCommerce products using WooCommerce API"""
    try:
        data = request.get_json()
        search_term = data.get('search_term', '').strip()

        if not search_term:
            return jsonify({'error': 'Search term required'}), 400

        products = search_woocommerce_products(search_term)

        # Format products for frontend
        formatted_products = []
        for product in products:
            # Format WooCommerce products
            formatted_products.append({
                'id': product['id'],
                'name': product['name'],
                'sku': product.get('sku', ''),
                'featured_image': product.get('images', [{}])[0].get('src', '') if product.get('images') else '',
                'status': product['status']
            })

        return jsonify({'products': formatted_products})

    except Exception as e:
        return jsonify({'error': f'Search failed: {str(e)}'}), 500


@app.route('/proxy-stats', methods=['GET'])
def get_proxy_statistics():
    """Get proxy statistics and status"""
    if PROXY_MANAGER_AVAILABLE:
        stats = get_proxy_stats()
        return jsonify({
            'success': True,
            'proxy_manager_available': True,
            'stats': stats
        })
    else:
        return jsonify({
            'success': False,
            'proxy_manager_available': False,
            'message': 'Proxy manager not available'
        })


@app.route('/refresh-proxies', methods=['POST'])
def refresh_proxy_list():
    """Refresh the proxy list"""
    if PROXY_MANAGER_AVAILABLE:
        try:
            from proxy_manager import refresh_proxy_list
            refresh_proxy_list()
            return jsonify({
                'success': True,
                'message': 'Proxy list refreshed successfully'
            })
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f'Failed to refresh proxies: {str(e)}'
            })
    else:
        return jsonify({
            'success': False,
            'message': 'Proxy manager not available'
        })


@app.route('/upload-to-wordpress', methods=['POST'])
def upload_to_wordpress():
    """Upload images to WordPress and update product by title"""
    try:
        data = request.get_json()
        job_id = data.get('job_id')
        product_title = data.get('product_title', '').strip()
        product_description = data.get('product_description', '').strip()

        if not job_id or job_id not in download_status:
            return jsonify({'error': 'Invalid job ID'}), 400

        if not product_title:
            return jsonify({'error': 'Product title required'}), 400

        job_data = download_status[job_id]
        if job_data['status'] != 'completed':
            return jsonify({'error': 'Download job not completed'}), 400

        # Use scraped product info if available
        scraped_info = job_data.get('product_info', {})
        if scraped_info and scraped_info.get('name'):
            # Use scraped product name for search if no custom title provided
            if not product_title or product_title == scraped_info['name']:
                product_title = scraped_info['name']
                # Use scraped description if no custom description provided
                if not product_description and scraped_info.get('description'):
                    product_description = scraped_info['description']

        # Search for product by title
        print(f"Searching for product with title: '{product_title}'")
        products = search_woocommerce_products(product_title)
        print(f"Search results: {products}")

        if not products:
            print(f"No products found for title: '{product_title}'")
            return jsonify({'error': f'No product found with title: "{product_title}"'}), 404

        # Use the first matching product
        product = products[0]
        product_id = product['id']
        product_name = product['name']

        print(f"Found product: {product_name} (ID: {product_id})")

        # Upload images to WordPress
        image_ids = []
        image_urls = []

        print(f"Starting to upload {len(job_data['files'])} images...")

        for i, image_path in enumerate(job_data['files']):
            print(f"Uploading image {i+1}: {image_path}")
            success, media_id, media_url = upload_image_to_wordpress(
                image_path, product_name, i, product_description
            )

            if success:
                print(
                    f"Image {i+1} uploaded successfully - ID: {media_id}, URL: {media_url}")
                image_ids.append(media_id)
                image_urls.append(media_url)
            else:
                print(f"Failed to upload image {i+1}: {media_url}")
                return jsonify({'error': f'Failed to upload image {i+1}: {media_url}'}), 500

        print(f"All images uploaded. Image IDs: {image_ids}")
        print(f"Image URLs: {image_urls}")

        # Update product with new images
        main_index = WORDPRESS_CONFIG['main_image_index']
        gallery_indices = WORDPRESS_CONFIG['gallery_images']

        success, result = update_product_images(
            product_id, image_ids, main_index, gallery_indices, product_description)

        if success:
            # Clean up downloaded images after successful upload
            try:
                for image_path in job_data['files']:
                    if os.path.exists(image_path):
                        os.remove(image_path)
                        print(f"Cleaned up: {image_path}")

                # Remove the job from download_status since images are no longer needed
                del download_status[job_id]
                print(f"Removed job {job_id} from status tracking")

            except Exception as cleanup_error:
                print(f"Warning: Cleanup failed: {cleanup_error}")
                # Don't fail the upload if cleanup fails

            # Build success message
            message = f'Successfully updated "{product_name}" with {len(image_ids)} images'
            if product_description:
                message += f' and updated product description'
            message += '. Downloaded images have been cleaned up.'

            print(f"Returning success response: {message}")
            response_data = {
                'success': True,
                'message': message,
                'product_name': product_name,
                'image_ids': image_ids,
                'image_urls': image_urls
            }
            print(f"Response data: {response_data}")

            # Ensure proper response headers
            response = jsonify(response_data)
            response.headers['Content-Type'] = 'application/json'
            print(f"Response headers: {dict(response.headers)}")
            return response
        else:
            return jsonify({'error': f'Failed to update product: {result}'}), 500

    except Exception as e:
        print(f"Exception in upload_to_wordpress: {str(e)}")
        print(f"Exception type: {type(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Upload failed: {str(e)}'}), 500


@app.route('/upload-to-wordpress-by-name', methods=['POST'])
def upload_to_wordpress_by_name():
    """Upload images to WordPress and update product by name without requiring job ID"""
    try:
        data = request.get_json()
        product_title = data.get('product_title', '').strip()
        product_description = data.get('product_description', '').strip()
        # Direct image paths instead of job ID
        image_paths = data.get('image_paths', [])

        if not product_title:
            return jsonify({'error': 'Product title required'}), 400

        if not image_paths or not isinstance(image_paths, list):
            return jsonify({'error': 'Image paths required'}), 400

        # Validate that all image files exist
        valid_image_paths = []
        for image_path in image_paths:
            if os.path.exists(image_path) and os.path.isfile(image_path):
                valid_image_paths.append(image_path)
            else:
                print(f"Warning: Image file not found: {image_path}")

        if not valid_image_paths:
            return jsonify({'error': 'No valid image files found'}), 400

        print(
            f"Found {len(valid_image_paths)} valid image files out of {len(image_paths)} provided")

        # Search for product by title
        print(f"Searching for product with title: '{product_title}'")
        products = search_woocommerce_products(product_title)
        print(f"Search results: {products}")

        if not products:
            print(f"No products found for title: '{product_title}'")
            return jsonify({'error': f'No product found with title: "{product_title}"'}), 404

        # Use the first matching product
        product = products[0]
        product_id = product['id']
        product_name = product['name']

        print(f"Found product: {product_name} (ID: {product_id})")

        # Upload images to WordPress
        image_ids = []
        image_urls = []

        print(f"Starting to upload {len(valid_image_paths)} images...")

        for i, image_path in enumerate(valid_image_paths):
            print(f"Uploading image {i+1}: {image_path}")
            success, media_id, media_url = upload_image_to_wordpress(
                image_path, product_name, i, product_description
            )

            if success:
                print(
                    f"Image {i+1} uploaded successfully - ID: {media_id}, URL: {media_url}")
                image_ids.append(media_id)
                image_urls.append(media_url)
            else:
                print(f"Failed to upload image {i+1}: {media_url}")
                return jsonify({'error': f'Failed to upload image {i+1}: {media_url}'}), 500

        print(f"All images uploaded. Image IDs: {image_ids}")
        print(f"Image URLs: {image_urls}")

        # Update product with new images
        main_index = WORDPRESS_CONFIG['main_image_index']
        gallery_indices = WORDPRESS_CONFIG['gallery_images']

        success, result = update_product_images(
            product_id, image_ids, main_index, gallery_indices, product_description)

        if success:
            # Clean up downloaded images after successful upload
            try:
                for image_path in valid_image_paths:
                    if os.path.exists(image_path):
                        os.remove(image_path)
                        print(f"Cleaned up: {image_path}")

            except Exception as cleanup_error:
                print(f"Warning: Cleanup failed: {cleanup_error}")
                # Don't fail the upload if cleanup fails

            # Build success message
            message = f'Successfully updated "{product_name}" with {len(image_ids)} images'
            if product_description:
                message += f' and updated product description'
            message += '. Downloaded images have been cleaned up.'

            print(f"Returning success response: {message}")
            response_data = {
                'success': True,
                'message': message,
                'product_name': product_name,
                'image_ids': image_ids,
                'image_urls': image_urls
            }
            print(f"Response data: {response_data}")

            # Ensure proper response headers
            response = jsonify(response_data)
            response.headers['Content-Type'] = 'application/json'
            print(f"Response headers: {dict(response.headers)}")
            return response
        else:
            return jsonify({'error': f'Failed to update product: {result}'}), 500

    except Exception as e:
        print(f"Exception in upload_to_wordpress_by_name: {str(e)}")
        print(f"Exception type: {type(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Upload failed: {str(e)}'}), 500


@app.route('/get-downloaded-images', methods=['GET'])
def get_downloaded_images():
    """Get list of currently downloaded images without requiring job ID"""
    try:
        download_folder = app.config['UPLOAD_FOLDER']
        if not os.path.exists(download_folder):
            return jsonify({'images': [], 'count': 0})

        # Get all image files from downloads folder
        image_extensions = {'.jpg', '.jpeg', '.png', '.webp', '.gif'}
        image_files = []

        for filename in os.listdir(download_folder):
            file_path = os.path.join(download_folder, filename)
            if os.path.isfile(file_path):
                file_ext = os.path.splitext(filename)[1].lower()
                if file_ext in image_extensions:
                    image_files.append({
                        'path': file_path,
                        'filename': filename,
                        'size': os.path.getsize(file_path),
                        'modified': os.path.getmtime(file_path)
                    })

        # Sort by modification time (newest first)
        image_files.sort(key=lambda x: x['modified'], reverse=True)

        return jsonify({
            'images': image_files,
            'count': len(image_files)
        })

    except Exception as e:
        print(f"Exception in get_downloaded_images: {str(e)}")
        return jsonify({'error': f'Failed to get images: {str(e)}'}), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
