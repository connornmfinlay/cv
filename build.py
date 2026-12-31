#!/usr/bin/env python3
"""Build the CV: cv.yaml -> site/index.html and site/connor-finlay-cv.pdf"""
import os
import pathlib
import shutil
import subprocess
import tempfile

import jinja2
import yaml

ROOT = pathlib.Path(__file__).resolve().parent
SITE = ROOT / 'site'
PDF = 'connor-finlay-cv.pdf'
OWNER = 'connornmfinlay'
BROWSERS = ('google-chrome-stable', 'google-chrome', 'chromium', 'chromium-browser')


def links(p):
    """Work out where a project's title, code and badge should point."""
    demo = f'https://{OWNER}.github.io/projects/#{p["repo"]}'
    code = None if p.get('private') else f'https://github.com/{OWNER}/{p["repo"]}'
    run = f'{code}/actions/workflows/{p["workflow"]}' if code and p.get('workflow') else None
    return dict(p, title=p.get('title', p['repo']), private=bool(p.get('private')), demo_only=bool(p.get('demo')),
                code=code, run=run,
                demo=demo if p.get('demo') or p.get('private') else p.get('url'))


def render():
    cv = yaml.safe_load((ROOT / 'cv.yaml').read_text())
    cv['projects'] = [links(p) for p in cv['projects']]
    env = jinja2.Environment(loader=jinja2.FileSystemLoader(ROOT / 'templates'), autoescape=True,
                             undefined=jinja2.StrictUndefined, trim_blocks=True, lstrip_blocks=True)
    commit = os.environ.get('GITHUB_SHA', '')[:7]
    return env.get_template('cv.html.j2').render(cv=cv, pdf=PDF, commit=commit, repo=f'https://github.com/{OWNER}/cv')


def make_pdf(page, out):
    browser = next((b for b in BROWSERS if shutil.which(b)), None)
    if not browser:
        raise SystemExit('Chrome or Chromium is needed to make the PDF')
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        subprocess.run([browser, '--headless=new', '--disable-gpu', '--no-sandbox', '--no-pdf-header-footer',
                        f'--user-data-dir={tmp}', f'--print-to-pdf={out}', page.as_uri()],
                       check=True, timeout=90, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    SITE.mkdir(exist_ok=True)
    page = SITE / 'index.html'
    page.write_text(render())
    make_pdf(page, SITE / PDF)
    print(f'built {page.relative_to(ROOT)} and {PDF}')


if __name__ == '__main__':
    main()
