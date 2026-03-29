import datetime as dt
import json
import pdb
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup
from config import *
from dateutil.relativedelta import relativedelta

NAVER_URL = 'https://news.naver.com/main/list.naver?mode=LSD&mid=sec&sid1=101'
NAVER_HEADERS = { 'User-Agent': 'Mozilla/5.0 (Windows NT 6.0; WOW64; rv:24.0) Gecko/20100101 Firefox/24.0' }

# 마지마 페이지를 가져옴 
def fetch_last_page(datestr):
    url = f"{NAVER_URL}&date={datestr}&page=999"

    resp = requests.get(url)
    # print(resp.status_code)

    soup = BeautifulSoup(resp.text, 'html.parser')
    paging = soup.find('div', {'class': 'paging'})
    strong = paging.find('strong')

    last_page = int(strong.text)

    return last_page

# 페이지를 가져와서 뉴스 리스트를 파싱함
def fetch_news_list(datestr, page):
    print(f"Fetching page {page}...")

    url = f"{NAVER_URL}&date={datestr}&page={page}"

    resp = requests.get(url)
    soup = BeautifulSoup(resp.text, 'html.parser')

    list_body = soup.find('div', {'class': 'list_body'})

    buffer = []

    for item in list_body.find_all('li'):
        link = item.find_all('a')[-1]
        title = link.text.strip()

        url = link['href']
        parsed_url = urlparse(url)

        tokens = parsed_url.path.split('/')
        doc_id = 'nn-' + '-'.join(tokens[-2:])
        # nn : 네이버에서 가져왔음을 표기하기 위한거라 없어도 됨 

        entry = (doc_id, title, url)

        buffer.append(entry)

    return buffer

# 뉴스 본문 페이지에서 메타 정보를 파싱함
def parse_media_info(soup):
    media_info = soup.find('div', {'class': 'media_end_head_info_datestamp'})

    if media_info:
        datestr_list = media_info.find_all('span', {'class': 'media_end_head_info_datestamp_time'})

        link = media_info.find('a', {'class': 'media_end_head_origin_link'})
        source_url = link['href'] if link else ''

        return datestr_list, source_url

    else:
        raise RuntimeError()

# 뉴스 본문 페이지에서 날짜 정보 파싱함 
def parse_datestr(span):
    if span.has_attr('data-date-time'):
        datestr = span['data-date-time']
    elif span.has_attr('data-modify-date-time'):
        datestr = span['data-modify-date-time']
    else:
        raise RuntimeError('timestamp not found')

    date = dt.datetime.fromisoformat(datestr)

    return date

# 뉴스 본문 내용 가져옴 
# 어떤 콘텐츠를 가져올지는 바꿔볼 수 있음 
def fetch_news_body(url):
    resp = requests.get(url)
    soup = BeautifulSoup(resp.text, 'html.parser')

    title = soup.title.text.strip()

    node = soup.find('meta', {'property': 'og:article:author'})
    if node:
        content = node['content']

        if '네이버 스포츠' in content:
            return None
        if 'TV연예' in content:
            return None

        tokens = content.split('|')
        publisher = tokens[0].strip()
    else:
        return None

    datestr_list, source_url = parse_media_info(soup)

    if len(datestr_list) == 1:
        created_at = parse_datestr(datestr_list[0])
        updated_at = created_at
    elif len(datestr_list) == 2:
        created_at = parse_datestr(datestr_list[0])
        updated_at = parse_datestr(datestr_list[1])
    else:
        raise RuntimeError()

    body = soup.find('div', {'class': 'newsct_article'})

    assert body is not None

    body_text = body.text.strip()

    images = body.find_all('img')
    image_urls = [x.get('src') or x.get('data-src') for x in images]
    image_urls = list(set(image_urls))

    entry = {
        'title': title,
        'section': 'economy',
        'publisher': publisher,
        'created_at': created_at.isoformat(),
        'updated_at': updated_at.isoformat(),
        'source_url': source_url,
        'image_urls': image_urls,
        'body': body_text,
    }

    return entry

# OpenSearch에서 중복된 문서가 있는지 확인하기 위함 
def check_if_doc_exists(doc_id):
    url = f"{OPENSEARCH_URL}/news/_doc/{doc_id}"

    resp = requests.get(
        url = url,
        auth = OPENSEARCH_AUTH,
    )

    exists = resp.status_code == 200

    return exists

# OpenSearch에 뉴스 크롤링한 내용을 업로드함 
def upload_news_doc(doc_id, body):
    url = f"{OPENSEARCH_URL}/news/_doc/{doc_id}"

    resp = requests.put(
        url = url,
        headers = OPENSEARCH_HEADERS,
        auth = OPENSEARCH_AUTH,
        data = json.dumps(body),
    )

    assert resp.status_code // 100 == 2

# 날짜별로 뉴스 리스트를 가져와서 OpenSearch에 업로드함
def fetch_news_list_for_date(date):
    datestr = date.strftime('%Y%m%d')

    print(f"Fetching news list on {datestr}")

    last_page = fetch_last_page(datestr)

    for page in range(1, last_page + 1):
        items = fetch_news_list(datestr, page)

        for doc_id, title, url in items:
            print(f"[{doc_id}] {title}")

            if check_if_doc_exists(doc_id):
                continue

            body = fetch_news_body(url)
            if not body:
                continue

            upload_news_doc(doc_id, body)

# 메인 호출 
if __name__ == '__main__':
    base_date = dt.datetime(2025, 9, 1)

    for d in range(5):
        date = base_date + relativedelta(days=d)

        fetch_news_list_for_date(date)
