"""Tests for weibo/settings.py configuration."""
import os
import subprocess
import sys


def test_settings_importable():
    """BASE-01: settings.py 无语法错误，可正常导入。"""
    result = subprocess.run(
        [sys.executable, '-c', 'import weibo.settings'],
        capture_output=True, text=True
    )
    assert result.returncode == 0, f"Import failed: {result.stderr}"


def test_cookie_from_env():
    """BASE-02: Cookie 通过 os.getenv 从环境变量加载，非硬编码。"""
    with open('weibo/settings.py', 'r', encoding='utf-8') as f:
        content = f.read()
    assert "os.getenv('WEIBO_COOKIE'" in content or 'os.getenv("WEIBO_COOKIE"' in content, \
        "settings.py should load WEIBO_COOKIE from environment variable"
    assert 'SCF=' not in content, \
        "settings.py should not contain hardcoded Cookie value"
    assert 'load_dotenv()' in content, \
        "settings.py should call load_dotenv()"


def test_env_in_gitignore():
    """BASE-03: .env 在 .gitignore 中。"""
    with open('.gitignore', 'r', encoding='utf-8') as f:
        lines = [line.strip() for line in f.readlines()]
    assert '.env' in lines, ".env should be listed in .gitignore"


def test_requirements_complete():
    """BASE-04: requirements.txt 包含所有必要依赖。"""
    with open('requirements.txt', 'r', encoding='utf-8') as f:
        content = f.read().lower()
    assert 'scrapy' in content, "requirements.txt should include scrapy"
    assert 'python-dotenv' in content, "requirements.txt should include python-dotenv"
    assert 'pillow' in content, "requirements.txt should include Pillow"


def test_keyword_list_is_file():
    """KW-06: KEYWORD_LIST 指向 keyword_list.txt 文件路径（向后兼容）。"""
    with open('weibo/settings.py', 'r', encoding='utf-8') as f:
        content = f.read()
    assert "KEYWORD_LIST = 'keyword_list.txt'" in content or \
           'KEYWORD_LIST = "keyword_list.txt"' in content, \
        "KEYWORD_LIST should point to keyword_list.txt file"


def test_city_keywords_config():
    """CITY-01: settings.py 包含 CITY_KEYWORDS 字典配置。"""
    from weibo.settings import CITY_KEYWORDS
    assert isinstance(CITY_KEYWORDS, dict), "CITY_KEYWORDS should be a dict"
    assert 'shenzhen' in CITY_KEYWORDS, "CITY_KEYWORDS should have 'shenzhen' key"
    assert 'guangzhou' in CITY_KEYWORDS, "CITY_KEYWORDS should have 'guangzhou' key"


def test_city_keywords_files_exist():
    """CITY-02: CITY_KEYWORDS 中引用的文件都存在。"""
    from weibo.settings import CITY_KEYWORDS
    for city, filepath in CITY_KEYWORDS.items():
        if not os.path.isabs(filepath):
            filepath = os.path.join(os.getcwd(), filepath)
        assert os.path.isfile(filepath), \
            f"CITY_KEYWORDS['{city}'] points to non-existent file: {filepath}"
