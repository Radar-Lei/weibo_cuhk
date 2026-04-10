"""Tests for keyword files."""
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent

SHENZHEN_LINES = [
    '深圳 1号线', '深圳 罗宝线', '深圳 2号线', '深圳 蛇口线', '深圳 3号线', '深圳 龙岗线',
    '深圳 4号线', '深圳 龙华线', '深圳 5号线', '深圳 环中线', '深圳 6号线', '深圳 光明线',
    '深圳 6号线支线', '深圳 7号线', '深圳 西丽线', '深圳 9号线', '深圳 梅林线', '深圳 10号线',
    '深圳 坂田线', '深圳 11号线', '深圳 机场线', '深圳 12号线', '深圳 南宝线', '深圳 13号线',
    '深圳 石岩线', '深圳 14号线', '深圳 东部快线', '深圳 16号线', '深圳 龙坪线', '深圳 20号线',
    '深圳 福永线',
]

GUANGZHOU_LINES = [
    '广州 1号线', '广州 2号线', '广州 3号线', '广州 4号线', '广州 5号线', '广州 6号线',
    '广州 7号线', '广州 8号线', '广州 9号线', '广州 10号线', '广州 11号线', '广州 12号线',
    '广州 13号线', '广州 14号线', '广州 18号线', '广州 21号线', '广州 22号线', '广佛线',
    '广州 APM线',
]


def _load_city_keywords(city_file):
    """加载单个城市关键词文件，返回关键词列表。"""
    return [
        line.strip()
        for line in (ROOT / city_file).read_text(encoding='utf-8').splitlines()
        if line.strip()
    ]


def _load_keywords():
    """加载全部关键词（从三个城市文件合并），返回关键词列表。"""
    return (
        _load_city_keywords('keywords_shenzhen.txt')
        + _load_city_keywords('keywords_guangzhou.txt')
        + _load_city_keywords('keywords_hongkong.txt')
    )

def test_shenzhen_file_exists():
    """keywords_shenzhen.txt 文件存在。"""
    assert (ROOT / 'keywords_shenzhen.txt').exists()


def test_guangzhou_file_exists():
    """keywords_guangzhou.txt 文件存在。"""
    assert (ROOT / 'keywords_guangzhou.txt').exists()


def test_hongkong_file_exists():
    """keywords_hongkong.txt 文件存在。"""
    assert (ROOT / 'keywords_hongkong.txt').exists()


def test_city_files_exist():
    """keyword_list.txt 原始文件仍然存在（向后兼容）。"""
    assert (ROOT / 'keyword_list.txt').exists()


def test_shenzhen_lines_at_file_head():
    """深圳文件头部保留固定线路别名。"""
    keywords = _load_city_keywords('keywords_shenzhen.txt')
    assert keywords[:len(SHENZHEN_LINES)] == SHENZHEN_LINES


def test_guangzhou_lines_at_file_head():
    """广州文件头部保留固定线路别名。"""
    keywords = _load_city_keywords('keywords_guangzhou.txt')
    assert keywords[:len(GUANGZHOU_LINES)] == GUANGZHOU_LINES


def test_hongkong_keywords_have_city_prefix():
    """香港关键词应补上城市前缀。"""
    keywords = _load_city_keywords('keywords_hongkong.txt')
    expected = [
        '香港 港岛线',
        'Hong Kong Island Line',
        '香港 上环站',
        'Hong Kong Sheung Wan MTR station',
        'Hong Kong Ho Man Tin',
    ]
    for item in expected:
        assert item in keywords, f"Missing Hong Kong keyword: {item}"
    assert all(
        kw.startswith('香港 ') or kw.startswith('Hong Kong ')
        for kw in keywords
    )


def test_city_keywords_no_overlap():
    """三个城市关键词文件两两无重叠关键词。"""
    shenzhen = set(_load_city_keywords('keywords_shenzhen.txt'))
    guangzhou = set(_load_city_keywords('keywords_guangzhou.txt'))
    hongkong = set(_load_city_keywords('keywords_hongkong.txt'))
    assert shenzhen.isdisjoint(guangzhou)
    assert shenzhen.isdisjoint(hongkong)
    assert guangzhou.isdisjoint(hongkong)


def test_keyword_list_matches_combined_city_files():
    """兼容文件 keyword_list.txt 应与三城文件合并结果完全一致。"""
    assert _load_city_keywords('keyword_list.txt') == _load_keywords()


def test_no_duplicates():
    """关键词无重复。"""
    keywords = _load_keywords()
    assert len(keywords) == len(set(keywords))


def test_expected_keyword_counts():
    """三城文件和兼容文件的总量稳定。"""
    assert len(_load_city_keywords('keywords_shenzhen.txt')) == 337
    assert len(_load_city_keywords('keywords_guangzhou.txt')) == 416
    assert len(_load_city_keywords('keywords_hongkong.txt')) == 290
    assert len(_load_city_keywords('keyword_list.txt')) == 1043


def test_keyword_format():
    """关键词无首尾空白、无旧版“地铁”后缀，并符合新的城市前缀规则。"""
    keywords = _load_keywords()
    for kw in keywords:
        assert kw == kw.strip(), f"Keyword has leading/trailing whitespace: '{kw}'"
        assert kw, "Empty keyword found"
        assert not kw.startswith('#'), f"Comment line found in keywords: {kw}"

    assert all(
        kw.startswith('深圳 ') for kw in _load_city_keywords('keywords_shenzhen.txt')
    )
    assert all(
        kw.startswith('广州 ') or kw == '广佛线'
        for kw in _load_city_keywords('keywords_guangzhou.txt')
    )
    assert all(
        kw.startswith('香港 ') or kw.startswith('Hong Kong ')
        for kw in _load_city_keywords('keywords_hongkong.txt')
    )
    assert not any(kw.endswith(' 地铁') or kw.endswith(' 地鐵') for kw in keywords)
    assert not any(
        kw.startswith('深圳地铁') or kw.startswith('广州地铁')
        for kw in keywords
    )
