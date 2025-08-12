#!/usr/bin/env python3
"""
Debug script for eBay image detection
Run this to test the scraping function with a specific URL
"""

import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import scrape_ebay_product

def test_ebay_scraping(url):
    """Test the eBay scraping function with a specific URL"""
    print(f"Testing eBay scraping with URL: {url}")
    print("=" * 60)
    
    try:
        result, error = scrape_ebay_product(url)
        
        if error:
            print(f"❌ Error: {error}")
            return
        
        if result:
            print(f"✅ Success!")
            print(f"Product Name: {result.get('name', 'N/A')}")
            print(f"Product Description: {result.get('description', 'N/A')[:100]}...")
            print(f"Images Found: {len(result.get('images', []))}")
            
            if result.get('debug_info'):
                print("\n🐛 Debug Information:")
                print("-" * 40)
                print(result['debug_info'])
            
            if result.get('images'):
                print(f"\n🖼️  Image URLs:")
                for i, img_url in enumerate(result['images'], 1):
                    print(f"  {i}. {img_url}")
        else:
            print("❌ No result returned")
            
    except Exception as e:
        print(f"❌ Exception occurred: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    if len(sys.argv) > 1:
        url = sys.argv[1]
        test_ebay_scraping(url)
    else:
        print("Usage: python test_debug.py <eBay_URL>")
        print("Example: python test_debug.py https://www.ebay.com/itm/example")
        print("\nOr enter a URL when prompted:")
        url = input("Enter eBay product URL: ").strip()
        if url:
            test_ebay_scraping(url)
        else:
            print("No URL provided. Exiting.")
