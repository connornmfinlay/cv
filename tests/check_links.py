#!/usr/bin/env python3
"""Check that every link and status badge on the CV page answers."""
import os
import pathlib
import re
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

import build

OWN_PAGE = 'https://connornmfinlay.github.io/cv/'
BOTS_REFUSED = ('linkedin.com',)  # answers every script with an error, so a check there means nothing


def link_problem(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'cv-link-check'})
    for _ in range(3):
        try:
            with urllib.request.urlopen(req, timeout=15):
                return None
        except urllib.error.HTTPError as e:
            problem = f'{url} answered {e.code}'
            if e.code < 500 and e.code != 429:
                break
        except OSError as e:
            problem = f'{url} failed: {e}'
    return problem


def main():
    urls = sorted({u for u in re.findall(r'(?:href|src)="(https://[^"#]+)', build.render())
                   if not any(b in u for b in BOTS_REFUSED)})
    if os.environ.get('GITHUB_EVENT_NAME') == 'pull_request':
        urls = [u for u in urls if u != OWN_PAGE]  # this version is not deployed yet
    with ThreadPoolExecutor(8) as pool:
        problems = [p for p in pool.map(link_problem, urls) if p]
    for p in problems:
        print(f'::error::{p}' if os.environ.get('GITHUB_ACTIONS') else f'error: {p}')
    print(f'checked {len(urls)} links, {len(problems)} broken')
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
