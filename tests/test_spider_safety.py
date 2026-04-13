# -*- coding: utf-8 -*-
"""Tests for SAFE-03 (remove get_ip) and SAFE-04 (cookie validation)."""
import ast
import inspect

import pytest
import scrapy
from scrapy.exceptions import CloseSpider
from scrapy.http import HtmlResponse, Request

from weibo.middlewares import BanDetectionMiddleware, CookieExpiryMiddleware, StalledCrawlExtension
from weibo.spiders import search as search_module
from weibo.spiders.search import SearchSpider


def test_get_ip_removed():
    """SAFE-03: SearchSpider should not have a get_ip method."""
    assert not hasattr(SearchSpider, 'get_ip')


def test_no_requests_import():
    """SAFE-03: search.py should not import the requests library."""
    source = inspect.getsource(search_module)
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                assert alias.name != 'requests', "search.py should not import requests"
        if isinstance(node, ast.ImportFrom):
            assert node.module != 'requests', "search.py should not import from requests"


def test_ip_field_empty_string():
    """SAFE-03: weibo['ip'] should be assigned empty string, not get_ip()."""
    source = inspect.getsource(SearchSpider.parse_weibo)
    assert 'get_ip' not in source
    assert 'weibo["ip"] = ""' in source or "weibo['ip'] = ''" in source


def test_cookie_validation_exists():
    """SAFE-04: SearchSpider should have _validate_cookie and _generate_search_requests."""
    assert hasattr(SearchSpider, '_validate_cookie')
    assert hasattr(SearchSpider, '_generate_search_requests')


def test_start_requests_yields_validation_first():
    """SAFE-04: start_requests should reference _validate_cookie."""
    source = inspect.getsource(SearchSpider.start_requests)
    assert '_validate_cookie' in source


def test_cookie_expired_detection():
    """SAFE-04: _validate_cookie should raise CloseSpider on passport redirect."""
    spider = SearchSpider()
    req = Request('https://s.weibo.com/weibo?q=test')
    response = HtmlResponse(
        url='https://passport.weibo.com/sso/signin',
        request=req,
        body=b'<html></html>',
    )
    with pytest.raises(CloseSpider):
        result = spider._validate_cookie(response)
        if hasattr(result, '__next__'):
            list(result)  # consume generator to trigger exception


def test_cookie_expiry_middleware_closes_on_passport_redirect():
    """SAFE-05: 运行中跳到登录页时应立即停爬。"""
    spider = SearchSpider()
    middleware = CookieExpiryMiddleware()
    request = Request('https://s.weibo.com/weibo?q=test')
    response = HtmlResponse(
        url='https://passport.weibo.com/sso/signin',
        request=request,
        body=b'<html></html>',
    )

    with pytest.raises(CloseSpider) as exc_info:
        middleware.process_response(request, response, spider)
    assert exc_info.value.reason == 'cookie_expired'


def test_cookie_expiry_middleware_closes_on_login_page_markers():
    """SAFE-05: 搜索页若变成登录页内容，也应立即停爬。"""
    spider = SearchSpider()
    middleware = CookieExpiryMiddleware()
    request = Request('https://s.weibo.com/weibo?q=test')
    response = HtmlResponse(
        url='https://s.weibo.com/weibo?q=test',
        request=request,
        body=(
            '<html><head><title>微博安全登录</title></head>'
            '<body><a href="https://passport.weibo.com/">请登录后继续</a></body></html>'
        ).encode('utf-8'),
        encoding='utf-8',
    )

    with pytest.raises(CloseSpider) as exc_info:
        middleware.process_response(request, response, spider)
    assert exc_info.value.reason == 'cookie_expired'


def test_ban_detection_keeps_backoff_for_http_429():
    """SAFE-05: 429 仍走退避逻辑，不应误判为 Cookie 失效。"""

    class DummySettings:
        @staticmethod
        def getfloat(name, default):
            return default

    class DummyCrawler:
        settings = DummySettings()

    spider = SearchSpider()
    middleware = BanDetectionMiddleware(DummyCrawler())
    request = Request('https://s.weibo.com/weibo?q=test')
    response = HtmlResponse(
        url='https://s.weibo.com/weibo?q=test',
        request=request,
        body=b'<html></html>',
        status=429,
    )

    processed = middleware.process_response(request, response, spider)

    assert processed is response
    assert middleware.ban_count == 1
    assert spider.download_delay == 30


def test_stalled_crawl_extension_closes_after_max_stall():
    """停滞检测：连续 N 次检查无新页面时应关闭爬虫。"""

    class DummyStats:
        def __init__(self):
            self._values = {'response_received_count': 100}

        def get_value(self, key, default=0):
            return self._values.get(key, default)

    class DummyEngine:
        def __init__(self):
            self.closed_reason = None

        def close_spider(self, spider, reason):
            self.closed_reason = reason

    class DummyCrawler:
        def __init__(self):
            self.stats = DummyStats()
            self.engine = DummyEngine()

        class settings:
            @staticmethod
            def getint(name, default):
                return default

    crawler = DummyCrawler()
    ext = StalledCrawlExtension(crawler, check_interval=60, max_stall_count=3)
    spider = SearchSpider()

    # 模拟连续 3 次检查无新页面
    ext.last_response_count = 100
    for _ in range(2):
        ext._check_stall(spider)
        assert crawler.engine.closed_reason is None  # 未到阈值

    ext._check_stall(spider)
    assert crawler.engine.closed_reason == 'stalled_crawl'


def test_stalled_crawl_extension_resets_on_progress():
    """停滞检测：有新页面时应重置计数。"""

    class DummyStats:
        def __init__(self):
            self.count = 100

        def get_value(self, key, default=0):
            return self.count

    class DummyEngine:
        def __init__(self):
            self.closed_reason = None

        def close_spider(self, spider, reason):
            self.closed_reason = reason

    class DummyCrawler:
        def __init__(self):
            self.stats = DummyStats()
            self.engine = DummyEngine()

    crawler = DummyCrawler()
    ext = StalledCrawlExtension(crawler, check_interval=60, max_stall_count=3)
    spider = SearchSpider()

    ext.last_response_count = 100
    ext._check_stall(spider)
    ext._check_stall(spider)
    assert ext.stall_count == 2

    # 模拟有新页面
    crawler.stats.count = 150
    ext._check_stall(spider)
    assert ext.stall_count == 0
    assert crawler.engine.closed_reason is None
