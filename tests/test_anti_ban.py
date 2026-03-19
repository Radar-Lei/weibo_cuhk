# -*- coding: utf-8 -*-
"""SAFE-01, SAFE-02, SAFE-05 anti-ban tests."""

import types

import pytest
from scrapy.exceptions import CloseSpider
from scrapy.http import Request, Response


# ---------------------------------------------------------------------------
# SAFE-01: Download delay configuration
# ---------------------------------------------------------------------------

def test_download_delay_config():
    from weibo.settings import DOWNLOAD_DELAY, RANDOMIZE_DOWNLOAD_DELAY
    assert DOWNLOAD_DELAY == 15
    assert RANDOMIZE_DOWNLOAD_DELAY is True


def test_downloader_middlewares_config():
    from weibo.settings import DOWNLOADER_MIDDLEWARES
    # Default UA middleware disabled
    assert DOWNLOADER_MIDDLEWARES[
        'scrapy.downloadermiddlewares.useragent.UserAgentMiddleware'] is None
    # Custom middlewares registered
    assert DOWNLOADER_MIDDLEWARES[
        'weibo.middlewares.RandomUserAgentMiddleware'] == 400
    assert DOWNLOADER_MIDDLEWARES[
        'weibo.middlewares.BanDetectionMiddleware'] == 540


# ---------------------------------------------------------------------------
# SAFE-02: Random User-Agent middleware
# ---------------------------------------------------------------------------

def test_random_useragent_middleware():
    from weibo.middlewares import RandomUserAgentMiddleware

    mw = RandomUserAgentMiddleware()
    req = Request('http://test.com')
    mw.process_request(req, None)
    ua1 = req.headers.get('User-Agent')
    assert ua1 is not None

    # Collect UAs -- should have variation
    uas = set()
    for _ in range(10):
        r = Request('http://test.com')
        mw.process_request(r, None)
        uas.add(r.headers[b'User-Agent'])
    assert len(uas) > 1  # At least 2 distinct UAs


# ---------------------------------------------------------------------------
# Helpers for BanDetectionMiddleware tests
# ---------------------------------------------------------------------------

class MockSettings(dict):
    """Minimal settings object that supports getfloat."""

    def getfloat(self, key, default=0.0):
        val = self.get(key, default)
        return float(val)


class MockCrawler:
    def __init__(self, settings=None):
        self.settings = MockSettings(settings or {})


class MockSpider:
    def __init__(self):
        self.download_delay = 15
        self.name = 'test'


# ---------------------------------------------------------------------------
# SAFE-05: Ban detection & exponential backoff
# ---------------------------------------------------------------------------

def test_ban_detection_backoff():
    from weibo.middlewares import BanDetectionMiddleware

    crawler = MockCrawler(settings={'DOWNLOAD_DELAY': 15})
    mw = BanDetectionMiddleware(crawler)
    spider = MockSpider()
    req = Request('http://test.com')

    # 1st 403 -> delay=30
    resp = Response('http://test.com', status=403, request=req)
    mw.process_response(req, resp, spider)
    assert spider.download_delay == 30

    # 2nd 403 -> delay=60
    mw.process_response(req, resp, spider)
    assert spider.download_delay == 60

    # 3rd 403 -> delay=120
    mw.process_response(req, resp, spider)
    assert spider.download_delay == 120

    # 4th 403 -> CloseSpider
    with pytest.raises(CloseSpider):
        mw.process_response(req, resp, spider)


def test_ban_detection_reset():
    from weibo.middlewares import BanDetectionMiddleware

    crawler = MockCrawler(settings={'DOWNLOAD_DELAY': 15})
    mw = BanDetectionMiddleware(crawler)
    spider = MockSpider()
    req = Request('http://test.com')

    # Trigger one ban
    resp_403 = Response('http://test.com', status=403, request=req)
    mw.process_response(req, resp_403, spider)
    assert spider.download_delay == 30
    assert mw.ban_count == 1

    # Successful response resets
    resp_200 = Response('http://test.com', status=200, request=req)
    mw.process_response(req, resp_200, spider)
    assert mw.ban_count == 0
    assert spider.download_delay == 15


def test_ban_detection_login_redirect():
    from weibo.middlewares import BanDetectionMiddleware

    crawler = MockCrawler(settings={'DOWNLOAD_DELAY': 15})
    mw = BanDetectionMiddleware(crawler)
    spider = MockSpider()
    req = Request('http://test.com')

    # Redirect to passport.weibo.com triggers backoff
    resp = Response(
        'https://passport.weibo.com/sso/signin?entry=miniblog',
        status=200, request=req)
    mw.process_response(req, resp, spider)
    assert spider.download_delay == 30
    assert mw.ban_count == 1
