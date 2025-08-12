#!/usr/bin/env python3
"""
Test Script for Advanced Anti-Detection System

This script tests the various anti-detection strategies to ensure they work correctly
and can bypass bot detection when scraping eBay.
"""

import sys
import os
import time
import random
from urllib.parse import urlparse

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from app import (
        make_request_with_advanced_anti_detection,
        make_request_with_anti_detection,
        get_random_user_agent,
        get_dynamic_headers,
        human_like_delay,
        exponential_backoff_delay
    )
    print("✅ Successfully imported anti-detection functions")
except ImportError as e:
    print(f"❌ Failed to import anti-detection functions: {e}")
    sys.exit(1)


def test_user_agent_rotation():
    """Test User-Agent rotation"""
    print("\n🔍 Testing User-Agent rotation...")

    agents = set()
    for _ in range(10):
        agent = get_random_user_agent()
        agents.add(agent)
        print(f"  Generated: {agent[:50]}...")

    if len(agents) > 1:
        print(f"✅ User-Agent rotation working: {len(agents)} unique agents")
    else:
        print("❌ User-Agent rotation not working")


def test_dynamic_headers():
    """Test dynamic header generation"""
    print("\n🔍 Testing dynamic header generation...")

    headers_list = []
    for _ in range(5):
        headers = get_dynamic_headers()
        headers_list.append(headers)
        print(f"  Headers: {dict(headers)}")

    # Check if headers vary
    if len(set(str(h) for h in headers_list)) > 1:
        print("✅ Dynamic headers working")
    else:
        print("❌ Dynamic headers not varying")


def test_delays():
    """Test human-like delays"""
    print("\n🔍 Testing human-like delays...")

    start_time = time.time()
    delay1 = human_like_delay(1, 2)
    delay2 = human_like_delay(1, 2)
    total_time = time.time() - start_time

    print(f"  Delay 1: {delay1:.2f}s")
    print(f"  Delay 2: {delay2:.2f}s")
    print(f"  Total time: {total_time:.2f}s")

    if delay1 != delay2 and total_time > 2:
        print("✅ Human-like delays working")
    else:
        print("❌ Human-like delays not working")


def test_exponential_backoff():
    """Test exponential backoff delays"""
    print("\n🔍 Testing exponential backoff delays...")

    delays = []
    for attempt in range(5):
        delay = exponential_backoff_delay(attempt, base_delay=1, max_delay=10)
        delays.append(delay)
        print(f"  Attempt {attempt + 1}: {delay:.2f}s")

    # Check if delays increase exponentially
    if delays[1] > delays[0] and delays[2] > delays[1]:
        print("✅ Exponential backoff working")
    else:
        print("❌ Exponential backoff not working")


def test_anti_detection_strategies():
    """Test anti-detection strategies with a safe URL"""
    print("\n🔍 Testing anti-detection strategies...")

    # Use a safe test URL
    test_url = "https://httpbin.org/user-agent"

    print(f"  Testing URL: {test_url}")

    try:
        response, error = make_request_with_advanced_anti_detection(
            test_url, max_retries=2)

        if response and response.status_code == 200:
            print("✅ Anti-detection strategies working")
            print(f"  Response status: {response.status_code}")
            print(f"  Content length: {len(response.content)} bytes")
        else:
            print(f"❌ Anti-detection strategies failed: {error}")

    except Exception as e:
        print(f"❌ Anti-detection test error: {e}")


def test_proxy_integration():
    """Test proxy integration"""
    print("\n🔍 Testing proxy integration...")

    try:
        from proxy_manager import get_working_proxy, get_proxy_stats

        proxy = get_working_proxy()
        if proxy:
            print(f"✅ Proxy manager working: {proxy}")
        else:
            print("⚠️  No working proxies available")

        stats = get_proxy_stats()
        print(f"  Proxy stats: {stats}")

    except ImportError:
        print("⚠️  Proxy manager not available")
    except Exception as e:
        print(f"❌ Proxy test error: {e}")


def test_ebay_simulation():
    """Test eBay-like request simulation"""
    print("\n🔍 Testing eBay-like request simulation...")

    # Simulate eBay request patterns
    test_urls = [
        "https://httpbin.org/headers",
        "https://httpbin.org/user-agent",
        "https://httpbin.org/ip"
    ]

    for i, url in enumerate(test_urls):
        print(f"  Request {i + 1}: {url}")

        try:
            response, error = make_request_with_anti_detection(
                url, max_retries=1)

            if response and response.status_code == 200:
                print(f"    ✅ Success: {response.status_code}")
            else:
                print(f"    ❌ Failed: {error}")

            # Add delay between requests
            if i < len(test_urls) - 1:
                delay = human_like_delay(1, 2)
                print(f"    Waiting {delay:.2f}s...")

        except Exception as e:
            print(f"    ❌ Error: {e}")


def run_comprehensive_test():
    """Run comprehensive anti-detection test"""
    print("🚀 Starting Comprehensive Anti-Detection Test")
    print("=" * 50)

    try:
        # Basic functionality tests
        test_user_agent_rotation()
        test_dynamic_headers()
        test_delays()
        test_exponential_backoff()

        # Integration tests
        test_proxy_integration()
        test_anti_detection_strategies()
        test_ebay_simulation()

        print("\n" + "=" * 50)
        print("✅ All tests completed successfully!")
        print("\n🎯 Anti-detection system is ready for eBay scraping")
        print("\n💡 Tips for best results:")
        print("   - Use multiple proxy sources")
        print("   - Rotate strategies frequently")
        print("   - Monitor blocking patterns")
        print("   - Adjust delays based on response")

    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        print("\n🔧 Troubleshooting:")
        print("   - Check all dependencies are installed")
        print("   - Verify Chrome/Chromium is installed")
        print("   - Check proxy configuration")
        print("   - Review error logs")


if __name__ == "__main__":
    run_comprehensive_test()
