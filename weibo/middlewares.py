# -*- coding: utf-8 -*-

# Define here the models for your spider middleware
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/spider-middleware.html

import logging

from fake_useragent import UserAgent
from scrapy import signals
from scrapy.exceptions import CloseSpider


class WeiboSpiderMiddleware(object):
    # Not all methods need to be defined. If a method is not defined,
    # scrapy acts as if the spider middleware does not modify the
    # passed objects.

    @classmethod
    def from_crawler(cls, crawler):
        # This method is used by Scrapy to create your spiders.
        s = cls()
        crawler.signals.connect(s.spider_opened, signal=signals.spider_opened)
        return s

    def process_spider_input(self, response, spider):
        # Called for each response that goes through the spider
        # middleware and into the spider.

        # Should return None or raise an exception.
        return None

    def process_spider_output(self, response, result, spider):
        # Called with the results returned from the Spider, after
        # it has processed the response.

        # Must return an iterable of Request, dict or Item objects.
        for i in result:
            yield i

    def process_spider_exception(self, response, exception, spider):
        # Called when a spider or process_spider_input() method
        # (from other spider middleware) raises an exception.

        # Should return either None or an iterable of Request, dict
        # or Item objects.
        pass

    def process_start_requests(self, start_requests, spider):
        # Called with the start requests of the spider, and works
        # similarly to the process_spider_output() method, except
        # that it doesn’t have a response associated.

        # Must return only requests (not items).
        for r in start_requests:
            yield r

    def spider_opened(self, spider):
        spider.logger.info('Spider opened: %s' % spider.name)


class WeiboDownloaderMiddleware(object):
    # Not all methods need to be defined. If a method is not defined,
    # scrapy acts as if the downloader middleware does not modify the
    # passed objects.

    @classmethod
    def from_crawler(cls, crawler):
        # This method is used by Scrapy to create your spiders.
        s = cls()
        crawler.signals.connect(s.spider_opened, signal=signals.spider_opened)
        return s

    def process_request(self, request, spider):
        # Called for each request that goes through the downloader
        # middleware.

        # Must either:
        # - return None: continue processing this request
        # - or return a Response object
        # - or return a Request object
        # - or raise IgnoreRequest: process_exception() methods of
        #   installed downloader middleware will be called
        return None

    def process_response(self, request, response, spider):
        # Called with the response returned from the downloader.

        # Must either;
        # - return a Response object
        # - return a Request object
        # - or raise IgnoreRequest
        return response

    def process_exception(self, request, exception, spider):
        # Called when a download handler or a process_request()
        # (from other downloader middleware) raises an exception.

        # Must either:
        # - return None: continue processing this exception
        # - return a Response object: stops process_exception() chain
        # - return a Request object: stops process_exception() chain
        pass

    def spider_opened(self, spider):
        spider.logger.info('Spider opened: %s' % spider.name)


class RandomUserAgentMiddleware:
    """为每个请求设置随机 User-Agent。"""

    def __init__(self):
        self.ua = UserAgent(browsers=["Chrome", "Edge", "Firefox", "Safari"])

    @classmethod
    def from_crawler(cls, crawler):
        return cls()

    def process_request(self, request, spider):
        request.headers['User-Agent'] = self.ua.random


logger = logging.getLogger(__name__)


class BanDetectionMiddleware:
    """检测封禁信号并执行指数退避。"""

    def __init__(self, crawler):
        self.crawler = crawler
        self.ban_count = 0
        self.backoff_delays = [30, 60, 120]

    @classmethod
    def from_crawler(cls, crawler):
        return cls(crawler)

    def process_response(self, request, response, spider):
        is_banned = False

        if response.status in (403, 429):
            is_banned = True
            logger.warning('检测到 HTTP %d，触发退避 (第 %d 次)',
                          response.status, self.ban_count + 1)

        elif 'passport.weibo.com' in response.url:
            is_banned = True
            logger.warning('检测到登录页重定向，触发退避 (第 %d 次)',
                          self.ban_count + 1)

        if is_banned:
            self.ban_count += 1
            if self.ban_count > len(self.backoff_delays):
                logger.error('退避次数已达上限 (%d 次)，暂停爬虫', self.ban_count)
                raise CloseSpider('ban_detected')

            new_delay = self.backoff_delays[self.ban_count - 1]
            spider.download_delay = new_delay
            logger.warning('退避延迟调整为 %d 秒', new_delay)
            return response
        else:
            if self.ban_count > 0:
                self.ban_count = 0
                spider.download_delay = self.crawler.settings.getfloat(
                    'DOWNLOAD_DELAY', 15)
                logger.info('封禁信号消失，延迟恢复为 %d 秒',
                           spider.download_delay)

        return response
