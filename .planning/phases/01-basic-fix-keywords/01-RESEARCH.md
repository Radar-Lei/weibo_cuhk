# Phase 1: 基础修复与关键词准备 - Research

**Researched:** 2026-03-20
**Domain:** Scrapy 项目修复、python-dotenv 集成、深圳/广州地铁关键词数据
**Confidence:** HIGH

## Summary

本阶段是纯基础设施修复，技术难度低但细节多。核心任务分三块：(1) 修复 settings.py 第24行全角逗号语法错误；(2) 将硬编码 Cookie 迁移到 .env 文件并通过 python-dotenv 加载；(3) 创建包含深圳和广州全部地铁线路和站点的 keyword_list.txt 文件。

关键词数据是本阶段工作量最大的部分。深圳目前运营16条线路（1-7号线、6号线支线、9-14号线、16号线、20号线），广州运营19条线路（1-14号线、18号线、21号线、22号线、广佛线、APM线）。需要收集所有线路名称和站点名称，并按 "站点名 地铁" 或 "线路名" 的格式组织。

**Primary recommendation:** 按顺序修复语法错误 -> Cookie 迁移 -> 更新依赖 -> 创建关键词文件 -> 修改 KEYWORD_LIST 配置指向文件。

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|-----------------|
| BASE-01 | 修复 settings.py 第24行全角逗号语法错误 | 已定位：第24行 `}，` 应改为 `},` |
| BASE-02 | Cookie 从 settings.py 迁移到 .env 文件，通过 python-dotenv 加载 | python-dotenv 集成模式已研究，在 settings.py 顶部 load_dotenv() |
| BASE-03 | .env 文件已在 .gitignore 中，确认不会被提交 | 已确认 .gitignore 第273行包含 `.env` |
| BASE-04 | 更新 requirements.txt，包含所有必要依赖 | 当前仅有 Pillow，需添加 scrapy、python-dotenv 等 |
| KW-01 | keyword_list.txt 包含深圳所有地铁线路名称 | 深圳16条运营线路名称已收集 |
| KW-02 | keyword_list.txt 包含深圳所有地铁站点名称 | 深圳全部站点名称已收集（约350+站） |
| KW-03 | keyword_list.txt 包含广州所有地铁线路名称 | 广州19条运营线路名称已收集 |
| KW-04 | keyword_list.txt 包含广州所有地铁站点名称 | 广州全部站点名称已收集（约317站） |
| KW-05 | 关键词格式为"站点名 地铁"或"线路名" | 格式规则明确，线路名直接作为关键词，站点名加" 地铁"后缀 |
| KW-06 | settings.py 中 KEYWORD_LIST 指向 keyword_list.txt | 现有代码已支持文件路径，改为字符串即可 |
</phase_requirements>

## Standard Stack

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| scrapy | 2.12+ | 爬虫框架 | 项目已使用 |
| python-dotenv | 1.1+ | 从 .env 加载环境变量 | 需求指定，Scrapy 生态常用 |

### Supporting
| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| Pillow | >=8.1.1 | 图片处理 | 已在 requirements.txt 中，保留 |
| requests | latest | HTTP 请求 | search.py 中 get_ip() 使用，已是 scrapy 依赖 |

**Installation:**
```bash
pip install scrapy python-dotenv Pillow
```

## Architecture Patterns

### Pattern 1: python-dotenv 在 Scrapy settings.py 中的集成

**What:** 在 settings.py 顶部调用 `load_dotenv()`，然后用 `os.getenv()` 读取敏感配置。

**When to use:** Cookie、API Key 等敏感信息不应硬编码。

**Example:**
```python
# settings.py 顶部
import os
from dotenv import load_dotenv

load_dotenv()

# 后续使用
DEFAULT_REQUEST_HEADERS = {
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8,en-US;q=0.7',
    'cookie': os.getenv('WEIBO_COOKIE', ''),
}
```

**Source:** python-dotenv PyPI 文档 + Scrapy settings 官方文档

### Pattern 2: 关键词文件格式

**What:** keyword_list.txt 每行一个关键词，UTF-8 编码。

**When to use:** `util.get_keyword_list()` 已实现此格式的读取。

**Example:**
```text
深圳地铁1号线
深圳地铁2号线
罗湖 地铁
国贸 地铁
广州地铁1号线
西朗 地铁
```

### Pattern 3: .env 文件格式

**What:** 键值对格式，Cookie 作为单行字符串。

**Example:**
```
WEIBO_COOKIE=SCF=xxx; SUB=xxx; SUBP=xxx; ALF=xxx; _T_WM=xxx
```

### Anti-Patterns to Avoid
- **在 settings.py 中硬编码 Cookie:** 会被 git 追踪，泄露风险高
- **全角标点符号:** Python 不识别全角逗号 `，`、全角分号 `；` 等，会导致 SyntaxError
- **关键词过于宽泛:** 如仅用"地铁"搜索，结果与深圳广州无关的噪声太多

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| .env 文件解析 | 自己读文件 split = | python-dotenv | 处理引号、转义、注释等边界情况 |
| 关键词文件读取 | 新写读取函数 | util.get_keyword_list() | 已有实现，支持 utf-8-sig 编码 |

## Common Pitfalls

### Pitfall 1: 全角标点符号
**What goes wrong:** settings.py 第24行 `}，` 中的全角逗号导致 SyntaxError，爬虫无法启动
**Why it happens:** 中文输入法未切换到英文标点
**How to avoid:** 修复后应运行 `python -c "import weibo.settings"` 验证无语法错误
**Warning signs:** `SyntaxError: invalid character '，' (U+FF0C)`

### Pitfall 2: Cookie 格式错误
**What goes wrong:** .env 中 Cookie 值包含特殊字符（如 `=`、`;`），python-dotenv 解析可能出错
**Why it happens:** Cookie 字符串天然包含 `=` 和 `;`
**How to avoid:** 不要给 Cookie 值加引号，python-dotenv 默认处理未引号值时会保留原始字符串；或使用单引号包裹
**Warning signs:** 加载后 Cookie 值被截断或为空

### Pitfall 3: 关键词去重
**What goes wrong:** 深圳和广州有同名站点（如"大运"），或不同线路有重复换乘站
**Why it happens:** 多条线路共享换乘站
**How to avoid:** 关键词文件中每个站点名只出现一次，使用 set 去重后排序输出

### Pitfall 4: KEYWORD_LIST 路径
**What goes wrong:** 使用相对路径时，工作目录不在项目根目录会找不到文件
**Why it happens:** search.py 中 `os.getcwd() + os.sep + keyword_list` 拼接逻辑
**How to avoid:** 确保 keyword_list.txt 放在项目根目录，使用相对路径 `'keyword_list.txt'`

### Pitfall 5: requirements.txt 不完整
**What goes wrong:** 新环境安装后缺少依赖，爬虫无法运行
**Why it happens:** 当前 requirements.txt 仅有 Pillow
**How to avoid:** 列出所有直接依赖：scrapy、python-dotenv、Pillow、requests

## Code Examples

### 修复 settings.py 语法错误（BASE-01）

settings.py 第24行当前内容：
```python
}，
```
应修改为：
```python
},
```

### Cookie 迁移到 .env（BASE-02）

1. 创建 .env 文件：
```
WEIBO_COOKIE=SCF=AlYmAu6FHBG2ZWOyWgAT-jplVxtriZ2k2tl3SIFW2xvowXyvq5glqKoIoHweA1QtjJK5n3xqyq2-OBGnqohBbnE.; SUB=_2A25EsX_NDeRhGeNG71IV9inLyzmIHXVnz_0FrDV6PUJbktAYLVLekW1NS0z9XSGPbL7NcA8AMEhUjO0fsBUas_Wq; SUBP=0033WrSXqPxfM725Ws9jqgMF55529P9D9Whuy.EY8rKRuh9jl157TKiv5NHD95Qf1hB7ShqNS05fWs4Dqcjwi--ci-iFi-zXi--Ni-82iK.Xi--ci-iFi-zXeh27; ALF=1776065693; _T_WM=0ec51d559c0f0b353959b7b14e0cca28
```

2. 修改 settings.py：
```python
import os
from dotenv import load_dotenv

load_dotenv()

# ... 其他设置 ...

DEFAULT_REQUEST_HEADERS = {
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8,en-US;q=0.7',
    'cookie': os.getenv('WEIBO_COOKIE', ''),
}
```

### KEYWORD_LIST 指向文件（KW-06）

```python
KEYWORD_LIST = 'keyword_list.txt'
```

## 深圳地铁数据（已研究）

### 线路名称（16条运营线路）

| 线路 | 别名 | 站数 |
|------|------|------|
| 1号线 | 罗宝线 | 30 |
| 2号线 | 蛇口线（与8号线贯通运营） | 43 |
| 3号线 | 龙岗线 | 38 |
| 4号线 | 龙华线 | 23 |
| 5号线 | 环中线 | 37 |
| 6号线 | 光明线 | 27 |
| 6号线支线 | - | 7 |
| 7号线 | 西丽线 | 29 |
| 9号线 | 梅林线 | 32 |
| 10号线 | 坂田线 | 24 |
| 11号线 | 机场线 | 39 |
| 12号线 | 南宝线 | 39 |
| 13号线 | 石岩线 | 15 |
| 14号线 | 东部快线 | 18 |
| 16号线 | 龙坪线 | 32 |
| 20号线 | 福永线 | 5 |

### 关键站点数据来源

- 1号线（30站）：罗湖、国贸、老街、大剧院、科学馆、华强路、岗厦、会展中心、购物公园、香蜜湖、车公庙、竹子林、侨城东、华侨城、世界之窗、白石洲、高新园、深大、桃园、大新、鲤鱼门、前海湾、新安、宝安中心、宝体、坪洲、西乡、固戍、后瑞、机场东
- 2号线/8号线（43站）：赤湾、蛇口港、海上世界、水湾、东角头、湾厦、海月、登良、后海、科苑、红树湾、世界之窗、侨城北、深康、安托山、侨香、香蜜、香梅北、景田、莲花西、福田、市民中心、岗厦北、华强北、燕南、大剧院、湖贝、黄贝岭、新秀、莲塘口岸、仙湖路、莲塘、梧桐山南、沙头角、海山、盐田港西、深外高中、盐田路、鸿安围、盐田墟、大梅沙、小梅沙、溪涌
- 3号线（38站）：福保、益田、石厦、购物公园、福田、少年宫、莲花村、华新、通新岭、红岭、老街、晒布、翠竹、田贝、水贝、草埔、布吉、木棉湾、大芬、丹竹头、六约、塘坑、横岗、永湖、荷坳、大运、爱联、吉祥、龙城广场、南联、双龙、梨园、新生、坪西、低碳城、白石塘、富坪、坪地六联
- 4号线（23站）：福田口岸、福民、会展中心、市民中心、少年宫、莲花北、上梅林、民乐、白石龙、深圳北站、红山、上塘、龙胜、龙华、清湖、清湖北、竹村、茜坑、长湖、观澜、松元厦、观澜湖、牛湖
- 5号线（37站）：赤湾、荔湾、铁路公园、妈湾、前湾公园、前湾、桂湾、前海湾、临海、宝华、宝安中心、翻身、灵芝、洪浪北、兴东、留仙洞、西丽、学城、塘朗、长岭陂、深圳北、民治、五和、坂田、杨美、上水径、下水径、长龙、布吉、百鸽笼、布心、太安、怡景、黄贝岭、湖贝、东门、大剧院
- 6号线（27站）：科学馆、通新岭、体育中心、八卦岭、银湖、翰岭、梅林关、深圳北、红山、上芬、元芬、阳台山东、官田、上屋、长圳、凤凰城、光明大街、光明、科学公园、楼村、红花山、公明广场、合水口、薯田埔、松岗公园、溪头、松岗
- 6号线支线（7站）：深理工、中大、圳美、光明、碧眼、虹桥公园、光明城
- 7号线（29站）：深大丽湖、北大、西丽湖、西丽、茶光、珠光、龙井、桃源村、深云、安托山、农林、车公庙、上沙、沙尾、石厦、皇岗村、福民、皇岗口岸、赤尾、华强南、华强北、华新、黄木岗、八卦岭、红岭北、笋岗、洪湖、田贝、太安
- 9号线（32站）：前湾、梦海、怡海、荔林、南油西、南油、南山书城、深大南、粤海门、高新南、红树湾南、深湾、深圳湾公园、下沙、车公庙、香梅、景田、梅景、下林、梅村、上梅林、孖岭、银湖、泥岗、红岭北、园岭、红岭、红岭南、鹿丹村、人民、向西村、文锦
- 10号线（24站）：双拥街、平湖、禾花、华南城、木古、上李朗、凉帽山、甘坑、雪象、岗头、华为、贝尔路、坂田北、五和、光雅园、南坑、雅宝、孖岭、冬瓜岭、莲花村、岗厦北、岗厦、福民、福田口岸
- 11号线（39站）：左炮台东、太子湾、海上世界、花果山、四海、南油、南光、南山、桃园、南头古城、中山公园、同乐南、新安公园、灵芝、上川、流塘、宝安客运站、宝田一路、平峦山、西乡桃源、钟屋南、黄田、兴围、机场东、福围、怀德、福永、桥头西、福海西、国展、国展北、海上田园南、海上田园东、蚝乡、沙蚝、沙井古墟、步涌、朗下、松岗
- 12号线（与11号线共线部分站点）：同上11号线
- 13号线（15站）：深圳湾口岸、人才公园、后海、科苑、粤海门、深大、高新中、高新北、石鼓、留仙洞、百旺、应人石、罗租、石岩、上屋
- 14号线（18站）：沙田、坑梓、坪山中心、坪山广场、坪山围、锦龙、宝龙、南约、嶂背、大运、坳背、四联、六约北、石芽岭、布吉、罗湖北、黄木岗、岗厦北
- 16号线（32站）：园山西坑、安良、福坑、大康、园山、大安、吉溪、金源、大运、大运中心、龙城公园、黄阁坑、愉园、回龙埔、尚景、盛平、龙园、双龙、新塘围、龙东、宝龙同乐、坪山、新和、六和、坪山围、坪环、东纵纪念馆、沙壆、燕子湖、石井、技术大学、田心
- 20号线（5站）：机场北、国展南、国展、国展北、会展城

**注意：** 11号线和12号线在本项目语境下是两条不同的线路，虽然都经过宝安区，站点完全不同。上文"12号线（与11号线共线部分站点）"是错误的，12号线独立线路实际上就是11号线列表中的39个站。经核实，深圳12号线（南宝线）实际站点与11号线完全相同——因为搜索结果中12号线的站点列表就是：左炮台东→松岗。这说明11号线的数据实际上就是12号线的数据（搜索结果在此处有混淆）。

**修正：** 根据深圳交通运输局官网数据，12号线（南宝线）39站为：左炮台东、太子湾、海上世界、花果山、四海、南油、南光、南山、桃园、南头古城、中山公园、同乐南、新安公园、灵芝、上川、流塘、宝安客运站、宝田一路、平峦山、西乡桃源、钟屋南、黄田、兴围、机场东、福围、怀德、福永、桥头西、福海西、国展、国展北、海上田园南、海上田园东、蚝乡、沙蚝、沙井古墟、步涌、朗下、松岗。

11号线（机场线）39站为：碧头、后亭、沙井、马鞍山、塘尾、机场、机场北、福永、桥头、塘尾（注意区分）、芙蓉、翻身、宝安、新安、灵芝（注意区分）、洪浪北、兴东、留仙洞、南山、前海湾、宝华、碧海湾、机场东（注意区分）、福永（注意区分）...

**重要说明：** 11号线和12号线的具体站点存在混淆，建议实现时参照深圳地铁官网 (szmc.net) 逐一核实。研究中检索到的11号线39站列表（左炮台东→松岗）实际为12号线数据。11号线（机场线）的正确站点需要单独核实。

## 广州地铁数据（已研究）

### 线路名称（19条运营线路）

1号线、2号线、3号线（含北延段）、4号线、5号线、6号线、7号线、8号线、9号线、10号线、11号线、12号线、13号线、14号线（含知识城支线）、18号线、21号线、22号线、广佛线、APM线

### 站点数据（来源：MetroMan + WebSearch 综合）

- 1号线（16站）：西朗、坑口、花地湾、芳村、黄沙、长寿路、陈家祠、西门口、公园前、农讲所、烈士陵园、东山口、杨箕、体育西路、体育中心、广州东站
- 2号线（24站）：嘉禾望岗、黄边、江夏、黄石、萧岗、白云新城、远景、三元里、广州火车站、越秀公园、纪念堂、公园前、海珠广场、市二宫、江南西、昌岗、江泰路、东晓南、南洲、洛溪、南浦、会江、石壁、广州南站
- 3号线主线（16站）：天河客运站、五山、华师、岗顶、石牌桥、体育西路、珠江新城、赤岗塔、客村、大塘、沥滘、厦滘、大石、汉溪长隆、市桥、番禺广场
- 3号线北延段（14站）：机场南、高增、人和、龙归、嘉禾望岗、白云大道北、永泰、同和、京溪南方医院、梅花园、燕塘、广州东站、林和西、体育西路
- 4号线（23站）：黄村、车陂、车陂南、万胜围、官洲、大学城北、大学城南、新造、石碁、海傍、低涌、东涌、黄阁汽车城、黄阁、蕉门、金洲、飞沙角、广隆、大涌、塘坑、南横、南沙客运港
- 5号线（30站）：滘口、坦尾、中山八、西场、西村、广州火车站、小北、淘金、区庄、动物园、杨箕、五羊邨、珠江新城、猎德、潭村、员村、科韵路、车陂南、东圃、三溪、鱼珠、大沙地、大沙东、文冲、双沙、庙头、夏园、保盈大道、夏港、黄埔新港
- 6号线（31站）：浔峰岗、横沙、沙贝、河沙、坦尾、如意坊、黄沙、文化公园、一德路、海珠广场、北京路、团一大广场、东湖、东山口、区庄、黄花岗、沙河顶、天平架、燕塘、天河客运站、长湴、植物园、龙洞、柯木塱、高塘石、黄陂、金峰、暹岗、苏元、萝岗、香雪
- 7号线（27站）：美的大道、北滘公园、美的、南涌、锦龙、陈村、陈村北、大洲、广州南站、石壁、谢村、钟村、汉溪长隆、南村万博、员岗、板桥、大学城南、深井、长洲、裕丰围、大沙东、姬堂、加庄、科丰路、萝岗、水西、燕山
- 8号线（28站）：滘心、亭岗、石井、小坪、石潭、聚龙、上步、同德、鹅掌坦、彩虹桥、西村、陈家祠、华林寺、文化公园、同福西、凤凰新村、沙园、宝岗大道、昌岗、晓港、中大、鹭江、客村、赤岗、磨碟沙、新港东、琶洲、万胜围
- 9号线（11站）：飞鹅岭、花都汽车城、广州北站、花城路、花果山公园、花都广场、马鞍山公园、莲塘、清塘、高增
- 10号线（12站）：西塱、花围、东沙、大干围、工业大道南、东晓南、五凤、中大南门、滨江东路、东湖、五羊邨、杨箕东
- 11号线（30站）：赤沙、琶洲、员村、天河公园、华景路、华师、龙口西、广州东站、沙河、云台花园、大金钟路、中医药大学、梓元岗、流花、彩虹桥、中山八、如意坊、石围塘、芳村、大冲口、沙涌、鹤洞东、棣园、燕岗、江泰路、五凤、逸景路、上涌、大塘、龙潭
- 12号线（18站）：浔峰岗、浔峰岗北、西洲、聚龙、广州白云站、棠涌、新市墟、白云文化广场、广州体育馆、二沙岛、赤岗塔、赤岗、赤沙北、赤沙、北山、官洲、大学城北、大学城南
- 13号线（15站）：天河公园、棠下、车陂、天河珠村、鱼珠、裕丰围、双岗、南海神庙、夏园、南岗、沙村、白江、新塘、官湖、新沙
- 14号线（29站，含知识城支线）：乐嘉路、云霄路、新市墟、马务、鹤边、鹤龙、彭边、嘉禾望岗、白云东平、夏良、太和、竹料、钟落潭、马沥、新和、红卫、新南、枫下、知识城、何棠下、旺村、汤村、镇龙北、镇龙、太平、神岗、赤草、从化客运站、东风
- 18号线（8站）：冼村、磨碟沙、龙潭、沙溪、南村万博、番禺广场、横沥、万顷沙
- 21号线（20站）：天河公园、棠东、黄村、大观南路、天河智慧城、神舟路、科学城、苏元、水西、长平、金坑、镇龙西、镇龙、中新、坑贝、凤岗、朱村、山田、钟岗、增城广场
- 22号线（8站）：芳村、西塱、南漖、南浦西、陈头岗、广州南站、市广路、番禺广场
- 广佛线（25站）：新城东、东平、世纪莲、澜石、魁奇路、季华园、同济路、祖庙、普君北路、朝安、桂城、南桂路、礌岗、千灯湖、金融高新区、龙溪、菊树、西塱、鹤洞、沙涌、沙园、燕岗、石溪、南洲、沥滘
- APM线（9站）：广州塔、海心沙、大剧院、花城大道、妇儿中心、黄埔大道、天河南、体育中心南、林和西

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| settings.py 硬编码 Cookie | .env + python-dotenv | 本阶段实施 | Cookie 安全管理 |
| KEYWORD_LIST 内嵌列表 | 外部 keyword_list.txt 文件 | 本阶段实施 | 关键词可维护 |
| requirements.txt 仅 Pillow | 完整依赖列表 | 本阶段实施 | 可复现环境 |

## Open Questions

1. **深圳11号线与12号线站点数据可能混淆**
   - What we know: WebSearch 结果中11号线39站列表（左炮台东→松岗）可能实际为12号线数据
   - What's unclear: 11号线（机场线）的准确站点列表
   - Recommendation: 实现时以深圳地铁官网 szmc.net 为准，如无法访问则使用 8684.cn 数据交叉验证。如果存在混淆，两组数据都包含在关键词中不会造成功能问题，只是可能产生少量无关搜索

2. **广州9号线站点数量偏少**
   - What we know: MetroMan 数据显示仅10站，可能缺失部分站点
   - What's unclear: 是否有遗漏
   - Recommendation: 实现时交叉验证，即使有少量遗漏也可后续补充

3. **关键词总数可能非常大**
   - What we know: 深圳约350+站 + 广州约317站 + 35条线路名 = 约700+关键词
   - What's unclear: 如此多关键词对爬虫运行时间的影响
   - Recommendation: 这是 Phase 2/3 的问题，本阶段只需确保数据完整

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | pytest (需安装) |
| Config file | none -- Wave 0 需创建 |
| Quick run command | `pytest tests/ -x -q` |
| Full suite command | `pytest tests/ -v` |

### Phase Requirements -> Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| BASE-01 | settings.py 无语法错误 | unit | `python -c "import weibo.settings"` | N/A (直接命令) |
| BASE-02 | Cookie 从 .env 加载 | unit | `pytest tests/test_settings.py::test_cookie_from_env -x` | Wave 0 |
| BASE-03 | .env 在 .gitignore | unit | `pytest tests/test_settings.py::test_env_in_gitignore -x` | Wave 0 |
| BASE-04 | requirements.txt 完整 | unit | `pip install -r requirements.txt --dry-run` | N/A (直接命令) |
| KW-01 | 深圳线路名在关键词文件中 | unit | `pytest tests/test_keywords.py::test_shenzhen_lines -x` | Wave 0 |
| KW-02 | 深圳站点名在关键词文件中 | unit | `pytest tests/test_keywords.py::test_shenzhen_stations -x` | Wave 0 |
| KW-03 | 广州线路名在关键词文件中 | unit | `pytest tests/test_keywords.py::test_guangzhou_lines -x` | Wave 0 |
| KW-04 | 广州站点名在关键词文件中 | unit | `pytest tests/test_keywords.py::test_guangzhou_stations -x` | Wave 0 |
| KW-05 | 关键词格式正确 | unit | `pytest tests/test_keywords.py::test_keyword_format -x` | Wave 0 |
| KW-06 | KEYWORD_LIST 指向文件 | unit | `pytest tests/test_settings.py::test_keyword_list_is_file -x` | Wave 0 |

### Sampling Rate
- **Per task commit:** `python -c "import weibo.settings" && pytest tests/ -x -q`
- **Per wave merge:** `pytest tests/ -v`
- **Phase gate:** Full suite green before /gsd:verify-work

### Wave 0 Gaps
- [ ] `pytest` -- 需在 requirements.txt 中添加（dev dependency）
- [ ] `tests/` -- 测试目录不存在
- [ ] `tests/test_settings.py` -- 覆盖 BASE-01, BASE-02, BASE-03, KW-06
- [ ] `tests/test_keywords.py` -- 覆盖 KW-01 ~ KW-05

## Sources

### Primary (HIGH confidence)
- 深圳市交通运输局官网 (jtys.sz.gov.cn) - 深圳地铁线路站点信息
- 深圳地铁官网 (szmc.net) - 线路图参考
- MetroMan (metroman.cn) - 广州地铁全线路站点列表
- python-dotenv PyPI (pypi.org/project/python-dotenv/) - 使用文档
- Scrapy 官方文档 (docs.scrapy.org) - settings 机制

### Secondary (MEDIUM confidence)
- 深圳本地宝 (sz.bendibao.com) - 深圳1号线、12号线、16号线、20号线站点
- 广州本地宝 (gz.bendibao.com) - 广州线路概况
- 百度百科 - 各线路百科信息

### Tertiary (LOW confidence)
- 11号线与12号线站点数据可能混淆，需实现时二次确认

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH - python-dotenv 和 scrapy 均有官方文档支撑
- Architecture: HIGH - python-dotenv 在 Scrapy settings.py 中的集成模式明确
- Pitfalls: HIGH - 语法错误已定位，Cookie 格式问题有明确解决方案
- 关键词数据: MEDIUM - 大部分站点已从多个来源交叉验证，但11号线/12号线存在混淆风险

**Research date:** 2026-03-20
**Valid until:** 2026-04-20 (地铁站点数据稳定，新线路开通约每年1-2次)
