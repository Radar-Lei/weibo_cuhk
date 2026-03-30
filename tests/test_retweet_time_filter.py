# -*- coding: utf-8 -*-
"""测试：被转发的原始微博应按时间范围过滤，不保存超出搜索范围的数据。"""
import pytest
from scrapy.http import HtmlResponse, Request

from weibo.spiders.search import SearchSpider


def _build_card_html(mid, bid, user_id, nick_name, text, created_at,
                     retweet_mid=None, retweet_bid=None, retweet_uid=None,
                     retweet_nick=None, retweet_text=None, retweet_created_at=None):
    """构造一个微博搜索结果的 HTML card-wrap 片段。"""
    retweet_block = ''
    if retweet_mid:
        retweet_block = f'''
        <div class="card-comment">
            <div node-type="feed_list_forwardContent">
                <a href="/u/{retweet_uid}" nick-name="{retweet_nick}">@{retweet_nick}</a>
            </div>
            <p class="txt">{retweet_text}</p>
            <a action-type="feed_list_like" action-data="mid={retweet_mid}">赞</a>
            <ul class="act s-fr">
                <li><a>转发 0</a></li>
                <li><a>评论 0</a></li>
            </ul>
            <a class="woo-box-flex woo-box-alignCenter woo-box-justifyCenter">
                <span class="woo-like-count">0</span>
            </a>
            <p class="from">
                <a href="/u/{retweet_uid}/{retweet_bid}?ref=home">{retweet_created_at}</a>
                <a>微博网页版</a>
            </p>
        </div>
        '''

    return f'''
    <div class="card-wrap" mid="{mid}">
        <div class="card">
            <div class="card-feed">
                <div class="content">
                    <div class="info">
                        <div></div>
                        <div><a href="/u/{user_id}?ref=home" nick-name="{nick_name}">{nick_name}</a></div>
                    </div>
                    <p class="txt">\u200b {text}</p>
                </div>
            </div>
            <div class="card-act">
                <ul>
                    <li><a action-type="feed_list_forward">转发 0</a></li>
                    <li><a action-type="feed_list_comment">评论 0</a></li>
                    <li><a action-type="feed_list_like"><button><span></span><span>0</span></button></a></li>
                </ul>
            </div>
            <div class="from">
                <a href="/u/{user_id}/{bid}?ref=home">{created_at}</a>
                <a>微博网页版</a>
            </div>
            {retweet_block}
        </div>
    </div>
    '''


def _make_response(html, keyword='测试', city='shenzhen'):
    """包装 HTML 为 Scrapy HtmlResponse。"""
    url = 'https://s.weibo.com/weibo?q=%s&page=1' % keyword
    request = Request(url=url, meta={'keyword': keyword, 'city': city})
    page = f'<html><body>{html}</body></html>'.encode('utf-8')
    return HtmlResponse(url=url, request=request, body=page, encoding='utf-8')


class TestRetweetTimeFilter:
    """被转发的原始微博时间范围过滤测试。"""

    def test_retweet_outside_range_not_yielded(self):
        """被转发的原始微博如果超出时间范围，不应作为独立条目输出。

        场景：搜索范围 2025-11-01 ~ 2026-01-31，
        转发者发布于 2025-12-01（范围内），
        被转发的原始微博发布于 2018-01-15（范围外）。
        期望：只输出转发者的微博，不输出原始微博。
        """
        spider = SearchSpider()
        assert spider.start_date == '2025-11-01'
        assert spider.end_date == '2026-01-31'

        # 微博页面实际使用中文日期格式
        html = _build_card_html(
            mid='100001', bid='abc123', user_id='u1', nick_name='转发者',
            text='转发微博', created_at='2025年12月01日 10:00',
            retweet_mid='200001', retweet_bid='def456', retweet_uid='u2',
            retweet_nick='原作者', retweet_text='原始微博内容',
            retweet_created_at='2018年01月15日 09:30',
        )
        response = _make_response(html)
        items = list(spider.parse_weibo(response))

        # 应该只有转发者的微博，不含超出范围的原始微博
        ids = [item['weibo']['id'] for item in items]
        assert '100001' in ids, '转发者的微博应被保存'
        assert '200001' not in ids, '超出时间范围的被转发原始微博不应被保存'

    def test_retweet_inside_range_is_yielded(self):
        """被转发的原始微博如果在时间范围内，应正常输出。

        场景：搜索范围 2025-11-01 ~ 2026-01-31，
        转发者发布于 2025-12-01（范围内），
        被转发的原始微博发布于 2025-11-20（范围内）。
        期望：两条微博都输出。
        """
        spider = SearchSpider()

        # 微博页面实际使用中文日期格式
        html = _build_card_html(
            mid='100002', bid='ghi789', user_id='u3', nick_name='转发者B',
            text='转发微博B', created_at='2025年12月01日 10:00',
            retweet_mid='200002', retweet_bid='jkl012', retweet_uid='u4',
            retweet_nick='原作者B', retweet_text='范围内原始微博',
            retweet_created_at='2025年11月20日 15:00',
        )
        response = _make_response(html)
        items = list(spider.parse_weibo(response))

        ids = [item['weibo']['id'] for item in items]
        assert '100002' in ids, '转发者的微博应被保存'
        assert '200002' in ids, '范围内的被转发原始微博应被保存'
