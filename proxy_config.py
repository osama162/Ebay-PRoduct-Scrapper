"""
Enhanced Proxy Configuration for Advanced Anti-Detection

This file contains comprehensive proxy configuration options for avoiding bot detection
when scraping eBay and other websites.
"""

# ============================================================================
# PROXY CONFIGURATION
# ============================================================================

# Enable/disable proxy usage
USE_PROXIES = True

# Proxy rotation settings
PROXY_ROTATION_ENABLED = True
PROXY_ROTATION_INTERVAL = 3  # Rotate every N requests (more aggressive)
# 'round_robin', 'random', 'performance_based', 'geographic', 'rotation_based'
PROXY_ROTATION_STRATEGY = 'performance_based'

# Proxy sources (free and paid)
PROXY_SOURCES = {
    'free': [
        'https://proxylist.geonode.com/api/proxy-list',
        'https://free-proxy-list.net/',
        'https://www.proxy-list.download/api/v1/get',
        'https://api.proxyscrape.com/v2/?request=get&protocol=http&timeout=10000&country=all&ssl=all&anonymity=all',
        'https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/http.txt',
        'https://raw.githubusercontent.com/clarketm/proxy-list/master/proxy-list-raw.txt',
        'https://raw.githubusercontent.com/sunny9577/proxy-scraper/master/proxies.txt',
        'https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/http.txt',
        'https://raw.githubusercontent.com/hookzof/socks5_list/master/proxy.txt',
        'https://raw.githubusercontent.com/saschazesiger/Free-Proxies/master/proxies.txt'
    ],
    'paid': [
        # Add your paid proxy service endpoints here
        # 'https://api.proxyscrape.com/v2/?request=get&protocol=http&timeout=10000&country=all&ssl=all&anonymity=all&apikey=YOUR_API_KEY',
        # 'https://api.proxymesh.com/v1/proxies?api_key=YOUR_API_KEY',
        # 'https://api.brightdata.com/proxy?username=YOUR_USERNAME&password=YOUR_PASSWORD',
    ]
}

# Manual proxy list (add your own proxies here)
MANUAL_PROXIES = [
    # Add your proxy servers here in format: 'http://ip:port' or 'https://ip:port'
    # Example: 'http://123.45.67.89:8080'
    # 'http://proxy1.example.com:8080',
    # 'http://proxy2.example.com:8080',
]

# Proxy quality filters
PROXY_QUALITY_FILTERS = {
    'min_speed': 1000,  # Minimum speed in ms
    'max_timeout': 10,  # Maximum timeout in seconds
    'min_anonymity': 'anonymous',  # Minimum anonymity level
    # Preferred countries
    'preferred_countries': ['US', 'CA', 'GB', 'DE', 'FR', 'AU'],
    'excluded_countries': ['CN', 'RU', 'IR', 'KP'],  # Excluded countries
}

# ============================================================================
# ADVANCED PROXY FEATURES
# ============================================================================

# Proxy chaining (use multiple proxies in sequence)
PROXY_CHAINING_ENABLED = False
PROXY_CHAIN_LENGTH = 2

# Geographic proxy rotation
GEOGRAPHIC_ROTATION_ENABLED = True
GEOGRAPHIC_ROTATION_INTERVAL = 10  # Rotate geographic location every N requests

# Proxy health monitoring
PROXY_HEALTH_MONITORING = True
HEALTH_CHECK_INTERVAL = 60  # Check proxy health every N seconds
HEALTH_CHECK_URL = 'https://httpbin.org/ip'  # URL to test proxy health

# Automatic proxy discovery
AUTO_DISCOVERY_ENABLED = True
DISCOVERY_INTERVAL = 300  # Discover new proxies every N seconds
MAX_DISCOVERY_ATTEMPTS = 5

# ============================================================================
# PROXY PERFORMANCE OPTIMIZATION
# ============================================================================

# Proxy scoring system
PROXY_SCORING_ENABLED = True
SCORING_FACTORS = {
    'speed': 0.4,  # 40% weight for speed
    'reliability': 0.3,  # 30% weight for reliability
    'anonymity': 0.2,  # 20% weight for anonymity
    'geographic_diversity': 0.1,  # 10% weight for geographic diversity
}

# Proxy blacklisting
PROXY_BLACKLIST_ENABLED = True
BLACKLIST_THRESHOLD = 3  # Blacklist proxy after N consecutive failures
BLACKLIST_DURATION = 1800  # Keep proxy blacklisted for N seconds

# Proxy whitelisting
PROXY_WHITELIST_ENABLED = True
WHITELIST_THRESHOLD = 10  # Whitelist proxy after N consecutive successes
WHITELIST_DURATION = 3600  # Keep proxy whitelisted for N seconds

# ============================================================================
# EMERGENCY PROXY SETTINGS
# ============================================================================

# Emergency proxy fallback
EMERGENCY_FALLBACK_ENABLED = True
EMERGENCY_FALLBACK_PROXIES = [
    # Add emergency backup proxies here
    # These will be used when all other proxies fail
]

# Proxy failover
PROXY_FAILOVER_ENABLED = True
FAILOVER_THRESHOLD = 0.8  # Switch to failover when 80% of proxies fail
FAILOVER_DELAY = 60  # Wait N seconds before trying failover

# ============================================================================
# PROXY AUTHENTICATION
# ============================================================================

# Proxy authentication
PROXY_AUTH_ENABLED = False
PROXY_AUTH_CREDENTIALS = {
    # Add proxy authentication credentials here
    # 'proxy1.example.com:8080': {'username': 'user1', 'password': 'pass1'},
    # 'proxy2.example.com:8080': {'username': 'user2', 'password': 'pass2'},
}

# ============================================================================
# PROXY ROTATION ALGORITHMS
# ============================================================================

# Round-robin rotation
ROUND_ROBIN_SETTINGS = {
    'enabled': True,
    'reset_interval': 100,  # Reset rotation every N requests
}

# Random rotation
RANDOM_ROTATION_SETTINGS = {
    'enabled': True,
    'seed_reset_interval': 50,  # Reset random seed every N requests
}

# Performance-based rotation
PERFORMANCE_BASED_SETTINGS = {
    'enabled': True,
    'performance_window': 100,  # Consider performance of last N requests
    'min_performance_threshold': 0.7,  # Minimum success rate to keep proxy
}

# Geographic rotation
GEOGRAPHIC_ROTATION_SETTINGS = {
    'enabled': True,
    'rotation_pattern': 'sequential',  # 'sequential', 'random', 'round_robin'
    'country_weights': {
        'US': 0.3,  # 30% of requests from US
        'CA': 0.2,  # 20% of requests from Canada
        'GB': 0.2,  # 20% of requests from UK
        'DE': 0.15,  # 15% of requests from Germany
        'FR': 0.1,  # 10% of requests from France
        'AU': 0.05,  # 5% of requests from Australia
    }
}

# ============================================================================
# PROXY TESTING AND VALIDATION
# ============================================================================

# Proxy testing
PROXY_TESTING_ENABLED = True
TEST_URLS = [
    'https://httpbin.org/ip',
    'https://api.ipify.org?format=json',
    'https://ipinfo.io/json',
    'https://httpbin.org/user-agent',
]

# Test parameters
TEST_PARAMETERS = {
    'timeout': 10,
    'max_retries': 2,
    'concurrent_tests': 5,
    'test_interval': 300,  # Test proxies every N seconds
}

# Validation criteria
VALIDATION_CRITERIA = {
    'min_response_time': 1000,  # Maximum response time in ms
    'max_timeout_rate': 0.2,  # Maximum timeout rate (20%)
    'min_success_rate': 0.8,  # Minimum success rate (80%)
    'required_headers': ['content-type', 'content-length'],
}

# ============================================================================
# DEBUG AND MONITORING
# ============================================================================

# Debug settings
DEBUG_MODE = True
LOG_PROXY_REQUESTS = True
LOG_PROXY_RESPONSES = False
SAVE_PROXY_SAMPLES = True
MAX_PROXY_SAMPLES = 20

# Monitoring
MONITOR_PROXY_PERFORMANCE = True
MONITOR_PROXY_HEALTH = True
MONITOR_GEOGRAPHIC_DISTRIBUTION = True
ALERT_ON_PROXY_FAILURE = True

# Performance metrics
PERFORMANCE_METRICS = {
    'track_response_times': True,
    'track_success_rates': True,
    'track_geographic_distribution': True,
    'track_rotation_patterns': True,
}

# ============================================================================
# SITE-SPECIFIC PROXY SETTINGS
# ============================================================================

# eBay-specific proxy settings
EBAY_PROXY_SETTINGS = {
    'preferred_countries': ['US', 'CA', 'GB', 'DE', 'FR'],
    'rotation_interval': 2,  # More aggressive rotation for eBay
    'max_concurrent_requests': 3,
    'request_delay': 3,  # Delay between requests when using same proxy
}

# WordPress-specific proxy settings
WORDPRESS_PROXY_SETTINGS = {
    'use_proxies': False,  # Usually don't need proxies for WordPress
    'rotation_interval': 10,
    'max_concurrent_requests': 5,
}

# ============================================================================
# EMERGENCY SETTINGS
# ============================================================================

# Emergency stop conditions
EMERGENCY_STOP_ON_PROXY_FAILURE_RATE = 0.9  # Stop if 90% of proxies fail
# Stop after 15 consecutive failures
EMERGENCY_STOP_ON_CONSECUTIVE_FAILURES = 15
# Stop if 80% of countries are blocked
EMERGENCY_STOP_ON_GEOGRAPHIC_BLOCKING = 0.8

# Automatic recovery
AUTO_RECOVERY_ENABLED = True
RECOVERY_DELAY = 600  # 10 minutes
MAX_RECOVERY_ATTEMPTS = 5
RECOVERY_STRATEGIES = [
    'refresh_proxy_list',
    'switch_to_backup_proxies',
    'reduce_request_frequency',
    'switch_to_different_countries',
]
