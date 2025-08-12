"""
Advanced Proxy Manager for Anti-Detection

This module provides automatic proxy discovery, testing, and rotation
to help avoid being blocked by eBay when scraping.
"""

import requests
import time
import random
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urlparse
import json
import os
from datetime import datetime, timedelta


class ProxyManager:
    def __init__(self):
        self.proxies = []
        self.working_proxies = []
        self.failed_proxies = set()
        self.proxy_scores = {}
        self.last_rotation = 0
        self.request_count = 0
        self.lock = threading.Lock()

        # Load configuration
        try:
            from proxy_config import PROXY_LIST, PROXY_ROTATION_INTERVAL
            self.proxies = PROXY_LIST.copy()
            self.rotation_interval = PROXY_ROTATION_INTERVAL
        except ImportError:
            self.proxies = []
            self.rotation_interval = 10

        # Initialize with free proxy sources
        self._discover_free_proxies()

    def _discover_free_proxies(self):
        """Discover free proxies from various sources"""
        sources = [
            self._get_proxies_from_proxylist(),
            self._get_proxies_from_free_proxy_list(),
            self._get_proxies_from_geonode()
        ]

        for source_proxies in sources:
            if source_proxies:
                self.proxies.extend(source_proxies)

        # Remove duplicates
        self.proxies = list(set(self.proxies))

        # Test all discovered proxies
        self._test_all_proxies()

    def _get_proxies_from_proxylist(self):
        """Get proxies from proxylist.geonode.com"""
        try:
            url = "https://proxylist.geonode.com/api/proxy-list?limit=100&page=1&sort_by=lastChecked&sort_type=desc&protocols=http%2Chttps&anonymityLevel=elite&anonymityLevel=anonymous"
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                proxies = []
                for proxy in data.get('data', []):
                    if proxy.get('protocol') in ['http', 'https']:
                        proxy_url = f"{proxy['protocol']}://{proxy['ip']}:{proxy['port']}"
                        proxies.append(proxy_url)
                return proxies
        except:
            pass
        return []

    def _get_proxies_from_free_proxy_list(self):
        """Get proxies from free-proxy-list.net"""
        try:
            url = "https://free-proxy-list.net/"
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                # Parse the HTML table to extract proxy information
                # This is a simplified parser - you might want to use BeautifulSoup
                lines = response.text.split('\n')
                proxies = []
                for line in lines:
                    if ':' in line and any(char.isdigit() for char in line):
                        parts = line.strip().split()
                        if len(parts) >= 2:
                            try:
                                ip = parts[0]
                                port = parts[1]
                                if ip.count('.') == 3 and port.isdigit():
                                    proxy_url = f"http://{ip}:{port}"
                                    proxies.append(proxy_url)
                            except:
                                continue
                return proxies
        except:
            pass
        return []

    def _get_proxies_from_geonode(self):
        """Get proxies from geonode.com"""
        try:
            url = "https://proxylist.geonode.com/api/proxy-list?limit=50&page=1&sort_by=lastChecked&sort_type=desc&filterUpTime=90&protocols=http%2Chttps"
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                proxies = []
                for proxy in data.get('data', []):
                    if proxy.get('protocol') in ['http', 'https']:
                        proxy_url = f"{proxy['protocol']}://{proxy['ip']}:{proxy['port']}"
                        proxies.append(proxy_url)
                return proxies
        except:
            pass
        return []

    def _test_proxy(self, proxy):
        """Test if a proxy is working"""
        try:
            test_urls = [
                'https://httpbin.org/ip',
                'https://api.ipify.org?format=json',
                'https://www.ebay.com/robots.txt'
            ]

            for test_url in test_urls:
                try:
                    proxies = {'http': proxy, 'https': proxy}
                    response = requests.get(
                        test_url,
                        proxies=proxies,
                        timeout=10,
                        headers={
                            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
                    )
                    if response.status_code == 200:
                        return True, response.elapsed.total_seconds()
                except:
                    continue

            return False, 0
        except:
            return False, 0

    def _test_all_proxies(self):
        """Test all discovered proxies in parallel"""
        with ThreadPoolExecutor(max_workers=10) as executor:
            future_to_proxy = {executor.submit(
                self._test_proxy, proxy): proxy for proxy in self.proxies}

            for future in as_completed(future_to_proxy):
                proxy = future_to_proxy[future]
                try:
                    is_working, response_time = future.result()
                    if is_working:
                        with self.lock:
                            self.working_proxies.append(proxy)
                            self.proxy_scores[proxy] = {
                                'response_time': response_time,
                                'success_count': 1,
                                'fail_count': 0,
                                'last_used': None
                            }
                    else:
                        with self.lock:
                            self.failed_proxies.add(proxy)
                except Exception as e:
                    with self.lock:
                        self.failed_proxies.add(proxy)

    def get_proxy(self):
        """Get a working proxy for use"""
        with self.lock:
            if not self.working_proxies:
                return None

            # Rotate proxy if needed
            if self.request_count % self.rotation_interval == 0:
                self._rotate_proxies()

            # Get proxy with best score
            best_proxy = min(self.working_proxies,
                             key=lambda p: self.proxy_scores[p]['response_time'])

            # Update usage stats
            self.proxy_scores[best_proxy]['last_used'] = datetime.now()
            self.proxy_scores[best_proxy]['success_count'] += 1

            self.request_count += 1
            return best_proxy

    def _rotate_proxies(self):
        """Rotate proxy list to avoid detection"""
        if len(self.working_proxies) > 1:
            # Move first proxy to end
            first_proxy = self.working_proxies.pop(0)
            self.working_proxies.append(first_proxy)

    def report_failure(self, proxy):
        """Report that a proxy failed"""
        with self.lock:
            if proxy in self.proxy_scores:
                self.proxy_scores[proxy]['fail_count'] += 1

                # Remove proxy if it fails too often
                if self.proxy_scores[proxy]['fail_count'] >= 3:
                    if proxy in self.working_proxies:
                        self.working_proxies.remove(proxy)
                    self.failed_proxies.add(proxy)

    def refresh_proxies(self):
        """Refresh proxy list by discovering new ones"""
        self._discover_free_proxies()

    def get_stats(self):
        """Get proxy statistics"""
        with self.lock:
            return {
                'total_proxies': len(self.proxies),
                'working_proxies': len(self.working_proxies),
                'failed_proxies': len(self.failed_proxies),
                'request_count': self.request_count,
                'last_rotation': self.last_rotation
            }


# Global proxy manager instance
proxy_manager = ProxyManager()


def get_working_proxy():
    """Get a working proxy from the manager"""
    return proxy_manager.get_proxy()


def report_proxy_failure(proxy):
    """Report proxy failure"""
    proxy_manager.report_failure(proxy)


def refresh_proxy_list():
    """Refresh the proxy list"""
    proxy_manager.refresh_proxies()


def get_proxy_stats():
    """Get proxy statistics"""
    return proxy_manager.get_stats()
