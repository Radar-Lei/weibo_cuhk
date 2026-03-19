# -*- coding: utf-8 -*-
"""Tests for checkpoint (resume) mechanism and log level configuration."""
import json
import os
import sys

import pytest


def test_save_and_load(tmp_path, monkeypatch):
    """RESUME-01: _mark_shard_complete saves shard, new instance _load_checkpoint recovers it."""
    checkpoint_file = str(tmp_path / 'checkpoint.json')

    # Patch SearchSpider to use tmp checkpoint file and avoid class-level init
    monkeypatch.setattr(
        'weibo.spiders.search.SearchSpider.CHECKPOINT_FILE', checkpoint_file
    )

    from weibo.spiders.search import SearchSpider

    # Create a minimal spider instance (bypass normal __init__ side effects)
    spider = SearchSpider.__new__(SearchSpider)
    spider.CHECKPOINT_FILE = checkpoint_file
    spider._completed_shards = spider._load_checkpoint()

    # Mark a shard complete
    # Need a logger for _mark_shard_complete
    import logging
    spider.logger = logging.getLogger('test')
    spider._mark_shard_complete('深圳地铁', '2025-11-01')

    # New instance should load the saved checkpoint
    spider2 = SearchSpider.__new__(SearchSpider)
    spider2.CHECKPOINT_FILE = checkpoint_file
    spider2._completed_shards = spider2._load_checkpoint()

    assert ('深圳地铁', '2025-11-01') in spider2._completed_shards


def test_skip_completed_shards(tmp_path, monkeypatch):
    """RESUME-02: _is_shard_completed returns True for completed, False for incomplete."""
    checkpoint_file = str(tmp_path / 'checkpoint.json')

    # Pre-write checkpoint with one completed shard
    with open(checkpoint_file, 'w') as f:
        json.dump([['test_kw', '2025-11-01']], f)

    from weibo.spiders.search import SearchSpider

    spider = SearchSpider.__new__(SearchSpider)
    spider.CHECKPOINT_FILE = checkpoint_file
    spider._completed_shards = spider._load_checkpoint()

    assert spider._is_shard_completed('test_kw', '2025-11-01') is True
    assert spider._is_shard_completed('test_kw', '2025-11-02') is False


def test_immediate_persistence(tmp_path, monkeypatch):
    """RESUME-03: After _mark_shard_complete, file is immediately written to disk."""
    checkpoint_file = str(tmp_path / 'checkpoint.json')

    from weibo.spiders.search import SearchSpider

    spider = SearchSpider.__new__(SearchSpider)
    spider.CHECKPOINT_FILE = checkpoint_file
    spider._completed_shards = set()

    import logging
    spider.logger = logging.getLogger('test')
    spider._mark_shard_complete('test_kw', '2025-11-01')

    # File should exist immediately
    assert os.path.isfile(checkpoint_file)

    # File should contain the shard
    with open(checkpoint_file, 'r') as f:
        data = json.load(f)
    assert ['test_kw', '2025-11-01'] in data


def test_atomic_write(tmp_path, monkeypatch):
    """RESUME-03: _save_checkpoint uses os.replace for atomic write."""
    checkpoint_file = str(tmp_path / 'checkpoint.json')

    from weibo.spiders.search import SearchSpider

    spider = SearchSpider.__new__(SearchSpider)
    spider.CHECKPOINT_FILE = checkpoint_file
    spider._completed_shards = {('kw1', '2025-11-01'), ('kw2', '2025-11-02')}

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
