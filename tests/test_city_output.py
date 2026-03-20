# -*- coding: utf-8 -*-
"""Tests for CsvPipeline city+month routing (OUTPUT-02, OUTPUT-03)."""
import csv
import os
from collections import OrderedDict
from unittest.mock import MagicMock

import pytest


def _make_item(city='shenzhen', keyword='深圳地铁1号线', created_at='2025-11-15 14:30'):
    """构造测试用 item 字典。"""
    weibo = OrderedDict([
        ('id', '5000000000001'),
        ('bid', 'abc123'),
        ('user_id', '1234567890'),
        ('screen_name', '测试用户'),
        ('text', '测试微博正文'),
        ('article_url', ''),
        ('location', ''),
        ('at_users', ''),
        ('topics', ''),
        ('reposts_count', '0'),
        ('comments_count', '0'),
        ('attitudes_count', '0'),
        ('created_at', created_at),
        ('source', 'iPhone'),
        ('pics', ''),
        ('video_url', ''),
        ('retweet_id', ''),
        ('ip', ''),
    ])
    item = {'weibo': weibo, 'keyword': keyword}
    if city:
        item['city'] = city
    return item


def test_csv_routes_to_shenzhen_dir(tmp_path, monkeypatch):
    """OUTPUT-02: city='shenzhen' 的 item 写入 results/shenzhen/ 目录。"""
    monkeypatch.chdir(tmp_path)
    from weibo.pipelines import CsvPipeline
    pipeline = CsvPipeline()
    spider = MagicMock()

    item = _make_item(city='shenzhen', created_at='2025-11-15 14:30')
    pipeline.process_item(item, spider)

    expected = tmp_path / 'results' / 'shenzhen' / '2025-11.csv'
    assert expected.is_file(), f"Expected {expected} to exist"


def test_csv_routes_to_guangzhou_dir(tmp_path, monkeypatch):
    """OUTPUT-02: city='guangzhou' 的 item 写入 results/guangzhou/ 目录。"""
    monkeypatch.chdir(tmp_path)
    from weibo.pipelines import CsvPipeline
    pipeline = CsvPipeline()
    spider = MagicMock()

    item = _make_item(city='guangzhou', created_at='2025-12-01 08:00')
    pipeline.process_item(item, spider)

    expected = tmp_path / 'results' / 'guangzhou' / '2025-12.csv'
    assert expected.is_file(), f"Expected {expected} to exist"


def test_csv_fallback_old_path(tmp_path, monkeypatch):
    """向后兼容: 无 city 字段时使用旧路径 结果文件/{keyword}/{keyword}.csv。"""
    monkeypatch.chdir(tmp_path)
    from weibo.pipelines import CsvPipeline
    pipeline = CsvPipeline()
    spider = MagicMock()

    item = _make_item(city='', keyword='test_kw', created_at='2025-11-15 14:30')
    pipeline.process_item(item, spider)

    expected = tmp_path / '结果文件' / 'test_kw' / 'test_kw.csv'
    assert expected.is_file(), f"Expected {expected} to exist"


def test_different_months_create_separate_files(tmp_path, monkeypatch):
    """OUTPUT-03: 同一城市不同月份生成独立 CSV 文件。"""
    monkeypatch.chdir(tmp_path)
    from weibo.pipelines import CsvPipeline
    pipeline = CsvPipeline()
    spider = MagicMock()

    pipeline.process_item(
        _make_item(city='shenzhen', created_at='2025-11-15 14:30'), spider)
    pipeline.process_item(
        _make_item(city='shenzhen', created_at='2025-12-01 08:00'), spider)

    assert (tmp_path / 'results' / 'shenzhen' / '2025-11.csv').is_file()
    assert (tmp_path / 'results' / 'shenzhen' / '2025-12.csv').is_file()


def test_csv_header_correct(tmp_path, monkeypatch):
    """CSV 首行为正确的 18 列 header。"""
    monkeypatch.chdir(tmp_path)
    from weibo.pipelines import CsvPipeline
    pipeline = CsvPipeline()
    spider = MagicMock()

    pipeline.process_item(
        _make_item(city='shenzhen', created_at='2025-11-15 14:30'), spider)

    csv_file = tmp_path / 'results' / 'shenzhen' / '2025-11.csv'
    with open(csv_file, 'r', encoding='utf-8-sig') as f:
        reader = csv.reader(f)
        header = next(reader)
    assert len(header) == 18
    assert header[0] == 'id'
    assert header[12] == '发布时间'


def test_invalid_created_at_fallback(tmp_path, monkeypatch):
    """created_at 格式异常时 month fallback 为 'unknown'。"""
    monkeypatch.chdir(tmp_path)
    from weibo.pipelines import CsvPipeline
    pipeline = CsvPipeline()
    spider = MagicMock()

    item = _make_item(city='shenzhen', created_at='invalid_date')
    pipeline.process_item(item, spider)

    expected = tmp_path / 'results' / 'shenzhen' / 'unknown.csv'
    assert expected.is_file(), f"Expected {expected} to exist for invalid date"
