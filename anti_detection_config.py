"""
Comprehensive Anti-Detection Configuration

This file contains all the configuration options for avoiding bot detection
when scraping eBay and other websites.
"""

# ============================================================================
# PROXY CONFIGURATION
# ============================================================================

# Enable/disable proxy usage
USE_PROXIES = True

# Proxy rotation settings
PROXY_ROTATION_ENABLED = True
PROXY_ROTATION_INTERVAL = 5  # Rotate every N requests
# 'round_robin', 'random', 'performance_based'
PROXY_ROTATION_STRATEGY = 'round_robin'

# Proxy sources (free and paid)
PROXY_SOURCES = {
    'free': [
        'https://proxylist.geonode.com/api/proxy-list',
        'https://free-proxy-list.net/',
        'https://www.proxy-list.download/api/v1/get',
    ],
    'paid': [
        # Add your paid proxy service endpoints here
        # 'https://api.proxyscrape.com/v2/?request=get&protocol=http&timeout=10000&country=all&ssl=all&anonymity=all',
    ]
}

# ============================================================================
# REQUEST PATTERN CONFIGURATION
# ============================================================================

# Request timing
MIN_DELAY_BETWEEN_REQUESTS = 2.0  # Minimum seconds between requests
MAX_DELAY_BETWEEN_REQUESTS = 8.0  # Maximum seconds between requests
RANDOM_DELAY_ENABLED = True

# Request limits
MAX_REQUESTS_PER_MINUTE = 25
MAX_REQUESTS_PER_HOUR = 800
MAX_REQUESTS_PER_DAY = 15000

# Rate limiting
RATE_LIMIT_ENABLED = True
# 'token_bucket', 'leaky_bucket', 'fixed_window'
RATE_LIMIT_STRATEGY = 'token_bucket'

# ============================================================================
# SESSION MANAGEMENT
# ============================================================================

# Session settings
SESSION_TIMEOUT = 300  # 5 minutes
MAX_SESSIONS_PER_DOMAIN = 3
COOKIE_PERSISTENCE = True
SESSION_ROTATION_ENABLED = True
SESSION_ROTATION_INTERVAL = 50  # Rotate every N requests

# Cookie management
COOKIE_ROTATION_ENABLED = True
COOKIE_ROTATION_INTERVAL = 30
PRESERVE_ESSENTIAL_COOKIES = True

# ============================================================================
# HEADER CONFIGURATION
# ============================================================================

# User-Agent rotation
USER_AGENT_ROTATION_ENABLED = True
USER_AGENT_ROTATION_INTERVAL = 3  # Rotate every N requests

# Header randomization
HEADER_RANDOMIZATION_ENABLED = True
RANDOMIZE_ACCEPT_LANGUAGE = True
RANDOMIZE_ACCEPT_ENCODING = True
RANDOMIZE_CACHE_CONTROL = True
RANDOMIZE_ACCEPT = True

# Custom headers
CUSTOM_HEADERS = {
    'DNT': '1',
    'Upgrade-Insecure-Requests': '1',
    'Sec-Fetch-Dest': 'document',
    'Sec-Fetch-Mode': 'navigate',
    'Sec-Fetch-Site': 'none',
    'Sec-Fetch-User': '?1',
}

# ============================================================================
# RETRY AND ERROR HANDLING
# ============================================================================

# Retry settings
MAX_RETRIES = 3
BASE_RETRY_DELAY = 2.0
MAX_RETRY_DELAY = 60.0
RETRY_JITTER_ENABLED = True
RETRY_JITTER_FACTOR = 0.1

# Error handling
RETRY_ON_STATUS_CODES = [403, 429, 500, 502, 503, 504, 509]
RETRY_ON_EXCEPTIONS = [
    'requests.exceptions.ConnectionError',
    'requests.exceptions.Timeout',
    'requests.exceptions.HTTPError'
]

# ============================================================================
# BLOCKING DETECTION
# ============================================================================

# Enable blocking detection
BLOCKING_DETECTION_ENABLED = True

# Keywords that indicate blocking
BLOCKING_KEYWORDS = [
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
    'account suspended'
]

# HTTP status codes that indicate blocking
BLOCKING_STATUS_CODES = [403, 429, 503, 509, 451]

# Response patterns that indicate blocking
BLOCKING_RESPONSE_PATTERNS = [
    r'captcha',
    r'blocked',
    r'rate.limit',
    r'bot.detection',
    r'security.check'
]

# ============================================================================
# SUCCESS INDICATORS
# ============================================================================

# Keywords that indicate successful scraping
SUCCESS_INDICATORS = [
    'ebay.com',
    'ebayimg.com',
    'product',
    'item',
    'listing',
    'price',
    'shipping',
    'seller'
]

# ============================================================================
# BROWSER FINGERPRINTING
# ============================================================================

# Browser fingerprinting evasion
EVADE_FINGERPRINTING = True

# Canvas fingerprinting
CANVAS_FINGERPRINTING_EVASION = True

# WebGL fingerprinting
WEBGL_FINGERPRINTING_EVASION = True

# Audio fingerprinting
AUDIO_FINGERPRINTING_EVASION = True

# Font fingerprinting
FONT_FINGERPRINTING_EVASION = True

# ============================================================================
# ADVANCED TECHNIQUES
# ============================================================================

# Request pattern variation
VARY_REQUEST_PATTERNS = True
RANDOMIZE_REQUEST_ORDER = True
ADD_RANDOM_PARAMETERS = True

# Timing variation
VARY_TIMING = True
HUMAN_LIKE_TYPING_SPEED = True
RANDOM_PAUSES = True

# Content variation
VARY_CONTENT = True
RANDOMIZE_QUERY_PARAMETERS = True
ADD_RANDOM_HEADERS = True

# ============================================================================
# DEBUG AND MONITORING
# ============================================================================

# Debug settings
DEBUG_MODE = True
LOG_REQUESTS = True
LOG_RESPONSES = False
SAVE_HTML_SAMPLES = True
MAX_HTML_SAMPLES = 10

# Monitoring
MONITOR_SUCCESS_RATE = True
MONITOR_BLOCKING_RATE = True
MONITOR_PROXY_PERFORMANCE = True
ALERT_ON_BLOCKING = True

# ============================================================================
# SITE-SPECIFIC SETTINGS
# ============================================================================

# eBay-specific settings
EBAY_SETTINGS = {
    'max_images_per_product': 5,
    'image_quality': 's-l1600',
    'respect_robots_txt': True,
    'crawl_delay': 2,
    'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

# WordPress-specific settings
WORDPRESS_SETTINGS = {
    'max_upload_size': 2097152,  # 2MB
    'allowed_image_types': ['jpg', 'jpeg', 'png', 'gif', 'webp'],
    'image_compression': True,
    'compression_quality': 85
}

# ============================================================================
# EMERGENCY SETTINGS
# ============================================================================

# Emergency stop conditions
EMERGENCY_STOP_ON_BLOCKING_RATE = 0.8  # Stop if 80% of requests are blocked
# Stop after 10 consecutive failures
EMERGENCY_STOP_ON_CONSECUTIVE_FAILURES = 10
EMERGENCY_STOP_ON_PROXY_FAILURE_RATE = 0.9  # Stop if 90% of proxies fail

# Automatic recovery
AUTO_RECOVERY_ENABLED = True
RECOVERY_DELAY = 300  # 5 minutes
MAX_RECOVERY_ATTEMPTS = 3
