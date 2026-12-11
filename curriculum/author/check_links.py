"""Check that every free resource linked from a lesson still loads.

YouTube videos are checked through YouTube's oEmbed endpoint (which fails for removed or private
videos); docs pages must also contain the #anchor they link to. Search links are skipped.

    python -B curriculum/author/check_links.py
"""

import json
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

CATALOG = Path(__file__).resolve().parents[1] / 'catalog.json'
HEADERS = {'User-Agent': 'Mozilla/5.0 (curriculum link check)'}


def fetch(url):
    request = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode('utf-8', 'replace')


def check(url):
    try:
        if 'youtube.com/watch' in url:
            title = json.loads(fetch('https://www.youtube.com/oembed?format=json&url=' + urllib.parse.quote(url, safe='')))['title']
            return url, None, title
        page, _, anchor = url.partition('#')
        body = fetch(page)
        if anchor and f'id="{anchor}"' not in body:
            return url, f'anchor #{anchor} not found', ''
        return url, None, ''
    except Exception as error:  # noqa: BLE001 - reported below
        return url, str(error), ''


def main():
    catalog = json.loads(CATALOG.read_text(encoding='utf-8'))
    urls = sorted({resource['url'] for lesson in catalog['lessons'] for resource in lesson.get('resources', [])
                   if '/results?search_query=' not in resource['url']})
    with ThreadPoolExecutor(10) as pool:
        results = list(pool.map(check, urls))
    broken = [(url, problem) for url, problem, _ in results if problem]
    for url, problem in broken:
        print(f'BROKEN {url}: {problem}')
    print(f'Checked {len(urls)} links: {len(urls) - len(broken)} working, {len(broken)} broken.')
    return 1 if broken else 0


if __name__ == '__main__':
    sys.exit(main())
