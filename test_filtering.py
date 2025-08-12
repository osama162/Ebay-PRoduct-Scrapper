#!/usr/bin/env python3
"""
Test script to verify eBay image URL filtering
"""

def is_valid_ebay_image_url(url):
    """Check if the URL matches the exact eBay image format"""
    # Must match: https://i.ebayimg.com/images/g/Uo0AAOSwjuBn3XlH/s-l1600.webp
    
    # Check if starts with correct domain and path
    starts_correct = url.startswith('https://i.ebayimg.com/images/g/')
    
    # Check if contains s-l1600.webp
    contains_size = '/s-l1600.webp' in url
    
    # Check if ends with .webp
    ends_webp = url.endswith('.webp')
    
    # Extract and check ID length (eBay IDs are typically 16-22 characters)
    if '/images/g/' in url:
        try:
            id_part = url.split('/images/g/')[1].split('/')[0]
            id_length = len(id_part)
            # eBay image IDs are typically between 16-22 characters
            correct_length = 16 <= id_length <= 22
        except:
            correct_length = False
    else:
        correct_length = False
    
    # Final result
    result = (starts_correct and contains_size and ends_webp and correct_length)
    
    return result


def test_url_filtering():
    """Test various URLs to ensure proper filtering"""
    
    # Valid eBay image URLs (should pass)
    valid_urls = [
        "https://i.ebayimg.com/images/g/Uo0AAOSwjuBn3XlH/s-l1600.webp",
        "https://i.ebayimg.com/images/g/ABC123DEF456GHI789JKL/s-l1600.webp",
        "https://i.ebayimg.com/images/g/1234567890123456789012/s-l1600.webp"
    ]
    
    # Invalid URLs (should fail)
    invalid_urls = [
        "https://i.ebayimg.com/images/g/Uo0AAOSwjuBn3XlH/s-l800.webp",  # Wrong size
        "https://i.ebayimg.com/images/g/Uo0AAOSwjuBn3XlH/s-l1600.jpg",  # Wrong format
        "https://i.ebayimg.com/images/g/Uo0AAOSwjuBn3XlH/s-l1600.png",  # Wrong format
        "https://example.com/images/g/Uo0AAOSwjuBn3XlH/s-l1600.webp",  # Wrong domain
        "https://i.ebayimg.com/images/g/Uo0AAOSwjuBn3XlH/s-l1600.webp?param=value",  # Has query params
        "https://i.ebayimg.com/images/g/Uo0AAOSwjuBn3XlH/s-l1600.webp#fragment",  # Has fragment
        "https://i.ebayimg.com/images/Uo0AAOSwjuBn3XlH/s-l1600.webp",  # Missing 'g/' part
        "https://i.ebayimg.com/images/g/ABC123/s-l1600.webp",  # ID too short
        "https://i.ebayimg.com/images/g/ABC123DEF456GHI789JKL123/s-l1600.webp",  # ID too long
        "https://i.ebayimg.com/images/g/Uo0AAOSwjuBn3XlH/s-l500.webp",  # Wrong size
        "https://i.ebayimg.com/images/g/Uo0AAOSwjuBn3XlH/s-l300.webp",  # Wrong size
        "https://i.ebayimg.com/images/g/Uo0AAOSwjuBn3XlH/s-l140.webp",  # Wrong size
        "https://i.ebayimg.com/images/g/Uo0AAOSwjuBn3XlH/s-l96.webp",   # Wrong size
        "https://i.ebayimg.com/images/g/Uo0AAOSwjuBn3XlH/s-l64.webp"    # Wrong size
    ]
    
    print("Testing eBay Image URL Filtering")
    print("=" * 50)
    
    print("\nVALID URLs (should pass):")
    print("-" * 30)
    for url in valid_urls:
        result = is_valid_ebay_image_url(url)
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {url}")
    
    print("\nINVALID URLs (should fail):")
    print("-" * 30)
    for url in invalid_urls:
        result = is_valid_ebay_image_url(url)
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {url}")
    
    print("\n" + "=" * 50)
    
    # Count results
    valid_count = sum(1 for url in valid_urls if is_valid_ebay_image_url(url))
    invalid_count = sum(1 for url in invalid_urls if not is_valid_ebay_image_url(url))
    
    print(f"Results: {valid_count}/{len(valid_urls)} valid URLs passed")
    print(f"Results: {invalid_count}/{len(invalid_urls)} invalid URLs correctly rejected")
    
    if valid_count == len(valid_urls) and invalid_count == len(invalid_urls):
        print("🎉 All tests passed! Filtering is working correctly.")
    else:
        print("❌ Some tests failed. Check the filtering logic.")


if __name__ == "__main__":
    test_url_filtering()
