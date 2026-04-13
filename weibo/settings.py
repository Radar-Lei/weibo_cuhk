# -*- coding: utf-8 -*-

import os
from dotenv import load_dotenv

load_dotenv()

BOT_NAME = 'weibo'
SPIDER_MODULES = ['weibo.spiders']
NEWSPIDER_MODULE = 'weibo.spiders'
COOKIES_ENABLED = False
TELNETCONSOLE_ENABLED = False
LOG_LEVEL = 'INFO'
DOWNLOAD_DELAY = 10
RANDOMIZE_DOWNLOAD_DELAY = True

DOWNLOADER_MIDDLEWARES = {
    'scrapy.downloadermiddlewares.useragent.UserAgentMiddleware': None,
    'weibo.middlewares.RandomUserAgentMiddleware': 400,
    'weibo.middlewares.CookieExpiryMiddleware': 550,
    'weibo.middlewares.BanDetectionMiddleware': 540,
}

EXTENSIONS = {
    'weibo.middlewares.StalledCrawlExtension': 500,
}
# 停滞检测：每 60 秒检查一次，连续 5 次无新页面则停止（共 5 分钟）
STALL_CHECK_INTERVAL = 60
STALL_MAX_COUNT = 5

RETRY_HTTP_CODES = [500, 502, 503, 504, 522, 524, 408, 429]
RETRY_TIMES = 3
DEFAULT_REQUEST_HEADERS = {
    'Accept':
    'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8,en-US;q=0.7',
    'cookie': os.getenv('WEIBO_COOKIE', ''),
}
ITEM_PIPELINES = {
    'weibo.pipelines.DuplicatesPipeline': 300,
    'weibo.pipelines.CsvPipeline': 301,
    # 'weibo.pipelines.MysqlPipeline': 302,
    # 'weibo.pipelines.MongoPipeline': 303,
    # 'weibo.pipelines.MyImagesPipeline': 304,
    # 'weibo.pipelines.MyVideoPipeline': 305
}
# 如'keyword_list.txt'，txt文件中每个关键词占一行
KEYWORD_LIST = 'keyword_list.txt'
# 城市关键词配置（优先于 KEYWORD_LIST）
CITY_KEYWORDS = {
    'hongkong': 'keywords_hongkong.txt',
}
WEIBO_TYPE = 0
CONTAIN_TYPE = 0
REGION = ['全部']
# 搜索的起始日期，为yyyy-mm-dd形式，搜索结果包含该日期
START_DATE = '2025-11-01'
# 搜索的终止日期，为yyyy-mm-dd形式，搜索结果包含该日期
END_DATE = '2026-03-31'
# 建议数值大小设置在40到50之间。
FURTHER_THRESHOLD = 46
# 图片文件存储路径
IMAGES_STORE = './'
# 视频文件存储路径
FILES_STORE = './'
# 配置MongoDB数据库
# MONGO_URI = 'localhost'
# 配置MySQL数据库，以下为默认配置，可以根据实际情况更改，程序会自动生成一个名为weibo的数据库，如果想换其它名字请更改MYSQL_DATABASE值
# MYSQL_HOST = 'localhost'
# MYSQL_PORT = 3306
# MYSQL_USER = 'root'
# MYSQL_PASSWORD = '123456'
# MYSQL_DATABASE = 'weibo'
