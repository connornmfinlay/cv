#!/usr/bin/env python3
"""Check the built CV: at most two pages, readable by applicant tracking systems, and nothing private in it."""
import json
import os
import pathlib
import re
import subprocess
import sys

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE = ROOT / 'site/index.html'
PDF = ROOT / 'site/connor-finlay-cv.pdf'
SECTIONS = ('Profile', 'Skills', 'Experience', 'Projects', 'Certifications and education', 'Languages')
PRIVATE = {
    'a phone number': r'(?<![\w/-])(?:\+\d{1,3}|0)[\s-]?\d{2,4}[\s-]?\d{3}[\s-]?\d{3,4}(?![\w-])',
    'a UK postcode': r'\b[A-Z]{1,2}\d[A-Z\d]? \d[A-Z]{2}\b',
    'a street address': r'\b\d+\s+(?:[A-Z][a-z]+\s)+(?:Street|St|Road|Rd|Crescent|Avenue|Lane)\b|\bSt(?:reet)?\s+\d+\b',
}


def private_details(text, email, extra=()):
    found = [name for name, rx in PRIVATE.items() if re.search(rx, text)]
    if set(re.findall(r'[\w.+-]+@[\w-]+\.[\w.]+', text)) - {email}:
        found.append('an email address other than the public one')
    # The blocked words are a repository secret, so report only that one matched, never which.
    if any(re.search(rx, text, re.I) for rx in extra):
        found.append('a word from the private blocklist')
    return found


def pdf(tool, *args):
    return subprocess.run([tool, *args], check=True, capture_output=True, text=True).stdout


def main():
    cv = yaml.safe_load((ROOT / 'cv.yaml').read_text())
    html = PAGE.read_text()
    text = pdf('pdftotext', '-layout', str(PDF), '-')
    pages = int(re.search(r'Pages:\s+(\d+)', pdf('pdfinfo', str(PDF))).group(1))
    problems = []
    if pages > 2:
        problems.append(f'the PDF has {pages} pages, the limit is 2')
    problems += [f'"{s}" is missing from the PDF text' for s in (cv['name'], cv['email'], *SECTIONS) if s not in text]
    extra = json.loads(os.environ.get('CV_BLOCKLIST') or '[]')
    if not extra:
        print('note: no private blocklist set, checking the built-in patterns only')
    source = (ROOT / 'cv.yaml').read_text()
    problems += [f'found {d}' for d in private_details('\n'.join((source, html, text)), cv['email'], extra)]
    for p in problems:
        print(f'::error::{p}' if os.environ.get('GITHUB_ACTIONS') else f'error: {p}')
    if not problems:
        print(f'ok: {pages} pages, all sections readable, nothing private')
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
