"""Collect independent platform rankings for the cross-platform overview."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import json
import re
import unicodedata
from urllib.parse import quote, urlencode, urlsplit


BEIJING = timezone(timedelta(hours=8))
LIMIT = 30
MAX_AGE = timedelta(hours=6)
DOUYIN = 'https://www.iesdouyin.com/share/billboard/'
BAIDU = 'https://top.baidu.com/board?tab=realtime'
TOUTIAO = 'https://www.toutiao.com/hot-event/hot-board/?origin=toutiao_pc'
BILIBILI = 'https://api.bilibili.com/x/web-interface/search/square?limit=25'
WEIBO_MIRROR = 'https://okdata.online/zh/tools/hot-search/weibo/'
ZHIHU_MIRROR = 'https://okdata.online/zh/tools/hot-search/zhihu/'
SEARCH_RENDERER = 'Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)'
STRUCTURED_DATA = re.compile(r'<script\b[^>]*\btype=["\']application/ld\+json["\'][^>]*>(.*?)</script>', re.S)


def local_time(text):
    parsed = datetime.fromisoformat(text)
    return parsed.astimezone(BEIJING) if parsed.tzinfo else parsed.replace(tzinfo=BEIJING)


def entry(rank, title, url, heat=None):
    if type(rank) is not int or rank <= 0 or not isinstance(title, str) or not title.strip():
        raise ValueError('榜单缺少有效名次或标题')
    if not isinstance(url, str) or urlsplit(url).scheme != 'https' or not urlsplit(url).hostname:
        raise ValueError('热榜条目缺少可复核的 HTTPS 地址')
    result = {'rank': rank, 'title': title.strip(), 'url': url}
    if type(heat) is int or isinstance(heat, str) and heat.strip():
        result['heat'] = str(heat)
    return result


def douyin(page):
    encoded = page.split('window._ROUTER_DATA = ', 1)[-1]
    data = json.JSONDecoder().raw_decode(encoded)[0]['loaderData']['billboard_page']
    return local_time(data['activeTime']), [
        entry(rank, item['word'], 'https://www.douyin.com/search/' + quote(item['word'], safe=''), item.get('hot_value'))
        for rank, item in enumerate(data['wordList'][:LIMIT], 1)
    ]


def baidu(page):
    match = re.search(r'<!--\s*s-data:(.*?)-->', page, re.S)
    if not match:
        raise ValueError('百度页面缺少榜单数据')
    data = json.loads(match[1])['data']
    board = next((item for item in data['cards'] if item.get('component') == 'rankList'), None)
    if data.get('curBoardName') != '热搜榜' or board is None:
        raise ValueError('百度页面榜名不匹配')
    rows = [item for item in board['content'] if not item.get('isTop')]
    return datetime.fromtimestamp(int(board['updateTime']), BEIJING), [
        entry(item['index'] + 1, item['word'], item['url'], item.get('hotScore')) for item in rows[:LIMIT]
    ]


def toutiao(page):
    board = json.loads(page)
    if board.get('status') != 'success':
        raise ValueError('今日头条未返回有效热榜')
    return None, [
        entry(rank, item['Title'], item['Url'].split('?', 1)[0], item.get('HotValue'))
        for rank, item in enumerate(board['data'][:LIMIT], 1)
    ]


def bilibili(page):
    result = json.loads(page)
    if result.get('code') != 0:
        raise ValueError('B 站未返回有效热搜')
    return None, [
        entry(rank, item['show_name'], 'https://search.bilibili.com/all?' + urlencode({'keyword': item['keyword']}), item.get('heat_score'))
        for rank, item in enumerate(result['data']['trending']['list'][:LIMIT], 1)
    ]


def mirror(page, expected_name):
    time = re.search(r'读取于\s*(\d{4}-\d{2}-\d{2} \d{2}:\d{2})（北京时间）', page)
    if not time:
        raise ValueError('榜单快照没有可复核的采集时间')
    for script in STRUCTURED_DATA.findall(page):
        for board in json.loads(script).get('@graph', []):
            if board.get('@type') == 'ItemList' and board.get('name') == expected_name:
                return local_time(time[1]), [
                    entry(item['position'], item['name'], item['url']) for item in board['itemListElement'][:LIMIT]
                ]
    raise ValueError('第三方快照榜名不匹配')


def collect_boards(download, error_details):
    specs = (
        ('抖音', '抖音热点榜', DOUYIN, douyin, 'official', SEARCH_RENDERER),
        ('百度', '百度热搜', BAIDU, baidu, 'official', 'Mozilla/5.0'),
        ('今日头条', '今日头条热榜', TOUTIAO, toutiao, 'official', 'Mozilla/5.0'),
        ('B 站', 'B 站热搜', BILIBILI, bilibili, 'official', 'Mozilla/5.0'),
        ('微博', '微博热搜', WEIBO_MIRROR, lambda page: mirror(page, '今日微博热搜榜'), 'mirror', 'Mozilla/5.0'),
        ('知乎', '知乎热榜', ZHIHU_MIRROR, lambda page: mirror(page, '今日知乎热榜'), 'mirror', 'Mozilla/5.0'),
    )

    def fetch(spec):
        platform, name, url, parse, kind, user_agent = spec
        board = {'platform': platform, 'name': name, 'url': url, 'kind': kind}
        try:
            updated, rows = parse(download(url, user_agent=user_agent))
            fetched = datetime.now(BEIJING)
            if not rows or len({item['rank'] for item in rows}) != len(rows):
                raise ValueError('榜单为空或名次重复')
            if updated and updated > fetched + timedelta(minutes=5):
                raise ValueError('数据时间晚于本次采集')
            board.update(fetched_at=fetched.isoformat(timespec='seconds'), entries=rows,
                         status='stale' if updated and fetched - updated > MAX_AGE else 'available')
            if updated:
                board['updated_at'] = updated.isoformat(timespec='seconds')
            return board, None
        except (OSError, ValueError, TypeError, KeyError, OverflowError, AttributeError) as error:
            detail = error_details(url, error)
            board.update(fetched_at=datetime.now(BEIJING).isoformat(timespec='seconds'),
                         status='unavailable', entries=[], error_code=detail['code'])
            return board, detail

    with ThreadPoolExecutor(max_workers=len(specs)) as pool:
        results = list(pool.map(fetch, specs))
    return [board for board, _ in results], [error for _, error in results if error]


def title_key(title):
    # Drop only presentation differences. Semantic merges require checking the event.
    key = ''.join(char for char in unicodedata.normalize('NFKC', title).casefold()
                  if not char.isspace() and unicodedata.category(char) != 'Cf')
    return key.strip('#') or title


def summarize(boards):
    groups = {}
    for board in boards:
        if board['status'] != 'available':
            continue
        platform = board['platform']
        for row in sorted(board['entries'], key=lambda item: item['rank']):
            item = groups.setdefault(title_key(row['title']), {'title': row['title'], 'hits': {}})
            item['hits'].setdefault(platform, row['rank'])
    ordered = sorted(groups.values(), key=lambda item: (-len(item['hits']), min(item['hits'].values()), item['title']))
    return [{'title': item['title'], 'hits': [{'platform': platform, 'rank': rank}
                                             for platform, rank in sorted(item['hits'].items(), key=lambda pair: pair[1])]}
            for item in ordered[:LIMIT]]
