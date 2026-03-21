"""Tests for keyword files completeness and format."""
import os


def _load_city_keywords(city_file):
    """加载单个城市关键词文件，返回关键词列表。"""
    path = os.path.join(os.path.dirname(__file__), '..', city_file)
    with open(path, 'r', encoding='utf-8') as f:
        return [line.strip() for line in f if line.strip()]


def _load_keywords():
    """加载全部关键词（从三个城市文件合并），返回关键词列表。"""
    shenzhen = _load_city_keywords('keywords_shenzhen.txt')
    guangzhou = _load_city_keywords('keywords_guangzhou.txt')
    hongkong = _load_city_keywords('keywords_hongkong.txt')
    return shenzhen + guangzhou + hongkong


def test_shenzhen_file_exists():
    """keywords_shenzhen.txt 文件存在。"""
    path = os.path.join(os.path.dirname(__file__), '..', 'keywords_shenzhen.txt')
    assert os.path.exists(path), "keywords_shenzhen.txt should exist in project root"


def test_guangzhou_file_exists():
    """keywords_guangzhou.txt 文件存在。"""
    path = os.path.join(os.path.dirname(__file__), '..', 'keywords_guangzhou.txt')
    assert os.path.exists(path), "keywords_guangzhou.txt should exist in project root"


def test_hongkong_file_exists():
    """keywords_hongkong.txt 文件存在。"""
    path = os.path.join(os.path.dirname(__file__), '..', 'keywords_hongkong.txt')
    assert os.path.exists(path), "keywords_hongkong.txt should exist in project root"


def test_city_files_exist():
    """keyword_list.txt 原始文件仍然存在（向后兼容）。"""
    path = os.path.join(os.path.dirname(__file__), '..', 'keyword_list.txt')
    assert os.path.exists(path), "keyword_list.txt should still exist for backward compatibility"


def test_city_keywords_no_overlap():
    """三个城市关键词文件两两无重叠关键词。"""
    shenzhen = set(_load_city_keywords('keywords_shenzhen.txt'))
    guangzhou = set(_load_city_keywords('keywords_guangzhou.txt'))
    hongkong = set(_load_city_keywords('keywords_hongkong.txt'))
    sz_gz = shenzhen & guangzhou
    assert len(sz_gz) == 0, f"Found overlap between shenzhen and guangzhou: {sz_gz}"
    sz_hk = shenzhen & hongkong
    assert len(sz_hk) == 0, f"Found overlap between shenzhen and hongkong: {sz_hk}"
    gz_hk = guangzhou & hongkong
    assert len(gz_hk) == 0, f"Found overlap between guangzhou and hongkong: {gz_hk}"


def test_city_keywords_combined_count():
    """合并后总数与原 keyword_list.txt 一致。"""
    combined = _load_keywords()
    # 加载原始文件进行比较
    path = os.path.join(os.path.dirname(__file__), '..', 'keyword_list.txt')
    with open(path, 'r', encoding='utf-8') as f:
        original = [line.strip() for line in f if line.strip()]
    assert len(combined) == len(original), \
        f"Combined count {len(combined)} != original count {len(original)}"


def test_no_duplicates():
    """关键词无重复。"""
    keywords = _load_keywords()
    assert len(keywords) == len(set(keywords)), \
        f"Found {len(keywords) - len(set(keywords))} duplicate keywords"


def test_shenzhen_lines():
    """KW-01: 包含深圳所有地铁线路名称。"""
    keywords = set(_load_keywords())
    expected_lines = [
        '深圳地铁1号线', '深圳地铁2号线', '深圳地铁3号线', '深圳地铁4号线',
        '深圳地铁5号线', '深圳地铁6号线', '深圳地铁6号线支线', '深圳地铁7号线',
        '深圳地铁9号线', '深圳地铁10号线', '深圳地铁11号线', '深圳地铁12号线',
        '深圳地铁13号线', '深圳地铁14号线', '深圳地铁16号线', '深圳地铁20号线',
    ]
    for line in expected_lines:
        assert line in keywords, f"Missing Shenzhen line: {line}"


def test_shenzhen_stations():
    """KW-02: 包含深圳地铁站点名称（抽样检查关键站点）。"""
    keywords = set(_load_keywords())
    sample_stations = [
        '罗湖 地铁',      # 1号线
        '赤湾 地铁',      # 2号线
        '布吉 地铁',      # 3号线
        '深圳北站 地铁',  # 4号线
        '前海湾 地铁',    # 5号线
        '松岗 地铁',      # 6号线
        '光明城 地铁',    # 6号线支线
        '车公庙 地铁',    # 7号线
        '文锦 地铁',      # 9号线
        '华为 地铁',      # 10号线
        '机场东 地铁',    # 11/12号线
        '石岩 地铁',      # 13号线
        '坑梓 地铁',      # 14号线
        '田心 地铁',      # 16号线
        '机场北 地铁',    # 20号线
    ]
    for station in sample_stations:
        assert station in keywords, f"Missing Shenzhen station: {station}"
    # 检查站点总数（深圳去重后约 350+）
    sz_stations = [k for k in keywords if k.endswith(' 地铁') and not k.startswith('广')]
    assert len(sz_stations) >= 300, \
        f"Expected >= 300 Shenzhen stations, got {len(sz_stations)}"


def test_guangzhou_lines():
    """KW-03: 包含广州所有地铁线路名称。"""
    keywords = set(_load_keywords())
    expected_lines = [
        '广州地铁1号线', '广州地铁2号线', '广州地铁3号线', '广州地铁4号线',
        '广州地铁5号线', '广州地铁6号线', '广州地铁7号线', '广州地铁8号线',
        '广州地铁9号线', '广州地铁10号线', '广州地铁11号线', '广州地铁12号线',
        '广州地铁13号线', '广州地铁14号线', '广州地铁18号线', '广州地铁21号线',
        '广州地铁22号线', '广佛线', '广州地铁APM线',
    ]
    for line in expected_lines:
        assert line in keywords, f"Missing Guangzhou line: {line}"


def test_guangzhou_stations():
    """KW-04: 包含广州地铁站点名称（抽样检查关键站点）。"""
    keywords = set(_load_keywords())
    sample_stations = [
        '西朗 地铁',       # 1号线
        '广州南站 地铁',   # 2号线
        '体育西路 地铁',   # 3号线
        '万胜围 地铁',     # 4号线
        '珠江新城 地铁',   # 5号线
        '香雪 地铁',       # 6号线
        '汉溪长隆 地铁',   # 7号线
        '凤凰新村 地铁',   # 8号线
        '广州北站 地铁',   # 9号线
        '广州东站 地铁',   # 1/3号线
        '广州塔 地铁',     # APM线
        '千灯湖 地铁',     # 广佛线
        '增城广场 地铁',   # 21号线
        '番禺广场 地铁',   # 22号线
        '万顷沙 地铁',     # 18号线
    ]
    for station in sample_stations:
        assert station in keywords, f"Missing Guangzhou station: {station}"
    # 总关键词至少 600
    gz_keywords = _load_keywords()
    assert len(gz_keywords) >= 600, \
        f"Expected >= 600 total keywords, got {len(gz_keywords)}"


def test_hongkong_lines():
    """HK-01: 包含港铁10条线路的繁体、简体、英文名。"""
    keywords = set(_load_keywords())
    expected_lines = [
        '港鐵觀塘綫', '港铁观塘线', 'MTR Kwun Tong Line',
        '港鐵荃灣綫', '港铁荃湾线', 'MTR Tsuen Wan Line',
        '港鐵港島綫', '港铁港岛线', 'MTR Island Line',
        '港鐵南港島綫', '港铁南港岛线', 'MTR South Island Line',
        '港鐵將軍澳綫', '港铁将军澳线', 'MTR Tseung Kwan O Line',
        '港鐵東涌綫', '港铁东涌线', 'MTR Tung Chung Line',
        '港鐵迪士尼綫', '港铁迪士尼线', 'MTR Disneyland Resort Line',
        '港鐵機場快綫', '港铁机场快线', 'Airport Express',
        '港鐵東鐵綫', '港铁东铁线', 'MTR East Rail Line',
        '港鐵屯馬綫', '港铁屯马线', 'MTR Tuen Ma Line',
    ]
    for line in expected_lines:
        assert line in keywords, f"Missing Hong Kong line: {line}"
    # 共 30 个线路关键词
    hk_line_kws = [k for k in keywords
                    if k.startswith('港鐵') or k.startswith('港铁')
                    or k.startswith('MTR ') or k == 'Airport Express']
    assert len(hk_line_kws) == 30, \
        f"Expected 30 HK line keywords, got {len(hk_line_kws)}"


def test_hongkong_stations():
    """HK-02: 包含港铁站点三语版本（抽样检查关键站点）。"""
    keywords = set(_load_keywords())
    sample_stations = [
        '旺角 地鐵', '旺角 地铁', 'Mong Kok MTR',
        '中環 地鐵', '中环 地铁', 'Central MTR',
        '金鐘 地鐵', '金钟 地铁', 'Admiralty MTR',
        '尖沙咀 地鐵', '尖沙咀 地铁', 'Tsim Sha Tsui MTR',
        '銅鑼灣 地鐵', '铜锣湾 地铁', 'Causeway Bay MTR',
    ]
    for station in sample_stations:
        assert station in keywords, f"Missing Hong Kong station: {station}"


def test_keyword_format():
    """KW-05: 关键词格式正确——线路名和站点名符合预期格式。"""
    keywords = _load_keywords()
    for kw in keywords:
        assert kw.strip() == kw, f"Keyword has leading/trailing whitespace: '{kw}'"
        assert len(kw) > 0, "Empty keyword found"
        assert not kw.startswith('#'), f"Comment line found in keywords: {kw}"
        is_line = '地铁' in kw and '号线' in kw
        is_line_alias = kw.startswith('深圳地铁') or kw.startswith('广州地铁')
        is_special_line = kw in ('广佛线',)
        is_station = kw.endswith(' 地铁')
        # 香港关键词
        is_hk_line = kw.startswith('港鐵') or kw.startswith('港铁')
        is_hk_en_line = kw.startswith('MTR ') or kw == 'Airport Express'
        is_hk_station_tc = kw.endswith(' 地鐵')
        is_hk_station_en = kw.endswith(' MTR')
        assert is_line or is_line_alias or is_special_line or is_station or \
            is_hk_line or is_hk_en_line or is_hk_station_tc or is_hk_station_en, \
            f"Keyword doesn't match expected format: '{kw}'"
