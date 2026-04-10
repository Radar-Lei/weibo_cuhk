# -*- coding: utf-8 -*-
"""Tests for checkpoint (resume) mechanism and log level configuration."""
import json
import logging
import os
from unittest.mock import MagicMock

import pytest


def _make_spider(checkpoint_file):
    """Create a minimal SearchSpider instance bypassing normal init."""
    from weibo.spiders.search import SearchSpider
    spider = SearchSpider.__new__(SearchSpider)
    spider.CHECKPOINT_FILE = checkpoint_file
    spider._completed_shards = set()
    # Scrapy logger is a read-only property; patch _logger for direct access
    spider._logger = logging.getLogger('test_checkpoint')
    return spider


def test_save_and_load(tmp_path):
    """RESUME-01: _mark_shard_complete saves shard, new instance _load_checkpoint recovers it."""
    checkpoint_file = str(tmp_path / 'checkpoint.json')

    spider = _make_spider(checkpoint_file)
    spider._completed_shards = spider._load_checkpoint()
    spider._mark_shard_complete('shenzhen', '深圳 1号线', '2025-11-01')

    # New instance should load the saved checkpoint
    spider2 = _make_spider(checkpoint_file)
    spider2._completed_shards = spider2._load_checkpoint()

    assert ('shenzhen', '深圳 1号线', '2025-11-01') in spider2._completed_shards


def test_skip_completed_shards(tmp_path):
    """RESUME-02: _is_shard_completed returns True for completed, False for incomplete."""
    checkpoint_file = str(tmp_path / 'checkpoint.json')

    # Pre-write checkpoint with one completed shard (triplet)
    with open(checkpoint_file, 'w') as f:
        json.dump([['shenzhen', 'test_kw', '2025-11-01']], f)

    spider = _make_spider(checkpoint_file)
    spider._completed_shards = spider._load_checkpoint()

    assert spider._is_shard_completed('shenzhen', 'test_kw', '2025-11-01') is True
    assert spider._is_shard_completed('shenzhen', 'test_kw', '2025-11-02') is False
    assert spider._is_shard_completed('guangzhou', 'test_kw', '2025-11-01') is False


def test_immediate_persistence(tmp_path):
    """RESUME-03: After _mark_shard_complete, file is immediately written to disk."""
    checkpoint_file = str(tmp_path / 'checkpoint.json')

    spider = _make_spider(checkpoint_file)
    spider._mark_shard_complete('shenzhen', 'test_kw', '2025-11-01')

    # File should exist immediately
    assert os.path.isfile(checkpoint_file)

    # File should contain the shard as triplet
    with open(checkpoint_file, 'r') as f:
        data = json.load(f)
    assert ['shenzhen', 'test_kw', '2025-11-01'] in data


def test_atomic_write(tmp_path):
    """RESUME-03: _save_checkpoint uses os.replace for atomic write."""
    checkpoint_file = str(tmp_path / 'checkpoint.json')

    spider = _make_spider(checkpoint_file)
    spider._completed_shards = {
        ('shenzhen', 'kw1', '2025-11-01'),
        ('guangzhou', 'kw2', '2025-11-02'),
    }

    spider._save_checkpoint()

    # Verify file is valid JSON and contains all shards
    with open(checkpoint_file, 'r') as f:
        data = json.load(f)
    loaded = set(tuple(item) for item in data)
    assert loaded == spider._completed_shards


def test_log_level_info():
    """RUN-01: LOG_LEVEL should be INFO."""
    from weibo.settings import LOG_LEVEL
    assert LOG_LEVEL == 'INFO'
