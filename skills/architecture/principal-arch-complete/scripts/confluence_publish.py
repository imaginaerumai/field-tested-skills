#!/usr/bin/env python3
"""Publish rendered diagram PNGs (plus the editable .drawio) to a Confluence Cloud page and
insert or replace one section that embeds them. Idempotent: re-runs upgrade attachments and
replace the section. Verifies storage references and byte-identical attachments afterwards.

    python3 confluence_publish.py spec.json [--dry-run]

spec.json (paths relative to the spec file):
{
  "base": "https://example.atlassian.net",
  "page": "123456789",
  "email": "user@example.com",
  "keychain_service": "confluence-api-token",        # macOS Keychain generic password
  "section_title": "Architecture views (C4)",
  "insert_before_heading_regex": "2\\\\. Requirements",  # used only when the section is new
  "intro": "Target views, most important first.",
  "source_file": "out/architecture.drawio",          # optional, linked from the intro
  "views": [{"title": "C1 · System context", "file": "out/c1.png", "caption": "..."}]
}
Token: never stored in files. Read from Keychain, or from env CONFLUENCE_API_TOKEN.
"""
import argparse
import base64
import hashlib
import html
import json
import os
import re
import subprocess
import time
import urllib.request
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('spec', type=Path)
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    spec = json.loads(a.spec.read_text())
    root = a.spec.resolve().parent
    base, page = spec['base'].rstrip('/'), spec['page']
    token = os.environ.get('CONFLUENCE_API_TOKEN') or subprocess.run(
        ['security', 'find-generic-password', '-s', spec['keychain_service'], '-a', spec['email'], '-w'],
        capture_output=True, text=True, check=True).stdout.strip()
    auth = 'Basic ' + base64.b64encode(f"{spec['email']}:{token}".encode()).decode()

    def api(path, method='GET', body=None, raw=False):
        req = urllib.request.Request(base + path, method=method, data=json.dumps(body).encode() if body else None,
                                     headers={'Authorization': auth, 'Content-Type': 'application/json'})
        with urllib.request.urlopen(req) as r:
            return r.read() if raw else json.load(r)

    files = [root / v['file'] for v in spec['views']] + ([root / spec['source_file']] if spec.get('source_file') else [])
    missing = [str(f) for f in files if not f.exists()]
    if missing:
        raise SystemExit(f'missing local files: {missing}')

    title = spec['section_title']
    parts = [f'<h2>{html.escape(title)}</h2>', f'<p>{html.escape(spec.get("intro", ""))}']
    if spec.get('source_file'):
        parts.append(f' Editable source: <ac:link><ri:attachment ri:filename="{Path(spec["source_file"]).name}" /></ac:link>.')
    parts.append('</p>')
    for v in spec['views']:
        fn = Path(v['file']).name
        parts += [f'<h3>{html.escape(v["title"])}</h3>',
                  f'<p><ac:image ac:align="center" ac:layout="center" ac:width="{v.get("width", 1200)}" '
                  f'ac:alt="{html.escape(v["title"])}"><ri:attachment ri:filename="{fn}" /></ac:image></p>',
                  f'<p>{html.escape(v.get("caption", ""))}</p>']
    section = ''.join(parts)

    page_json = api(f'/wiki/rest/api/content/{page}?expand=body.storage,version,space,title')
    body = page_json['body']['storage']['value']
    existing = re.search(rf'<h2[^>]*>{re.escape(html.escape(title))}</h2>.*?(?=<h2[ >]|$)', body, flags=re.S)
    if existing:
        new_body = body[:existing.start()] + section + body[existing.end():]
    else:
        anchor = re.search(rf'<h2[^>]*>{spec["insert_before_heading_regex"]}', body)
        if not anchor:
            raise SystemExit('anchor heading not found; refusing to guess placement')
        new_body = body[:anchor.start()] + section + body[anchor.start():]
    outside = body if not existing else body[:existing.start()] + body[existing.end():]
    stray = [f.name for f in files if f'ri:filename="{f.name}"' in outside]
    if stray:
        raise SystemExit(f'{stray} already embedded outside a section titled {title!r}. Someone renamed or moved the '
                         'section; set section_title to the current heading (their formatting will be replaced) or stop.')
    print('mode:', 'replace section' if existing else 'insert section', '| files:', [f.name for f in files])
    if a.dry_run:
        return

    for f in files:
        found = api(f'/wiki/rest/api/content/{page}/child/attachment?filename={f.name}')['results']
        path = f'/wiki/rest/api/content/{page}/child/attachment' + (f'/{found[0]["id"]}/data' if found else '')
        ctype = 'image/png' if f.suffix == '.png' else 'application/octet-stream'
        code = subprocess.run(['curl', '-s', '-o', '/dev/null', '-w', '%{http_code}', '-X', 'POST', base + path,
                               '-H', f'Authorization: {auth}', '-H', 'X-Atlassian-Token: nocheck',
                               '-F', f'file=@{f};type={ctype}', '-F', 'minorEdit=true'],
                              capture_output=True, text=True, check=True).stdout
        if code != '200':
            raise SystemExit(f'upload {f.name} failed: HTTP {code}')

    api(f'/wiki/rest/api/content/{page}', 'PUT', {
        'id': page, 'type': 'page', 'title': page_json['title'], 'space': {'key': page_json['space']['key']},
        'version': {'number': page_json['version']['number'] + 1, 'message': f'Diagrams: {title}'},
        'body': {'storage': {'value': new_body, 'representation': 'storage'}}})

    # An open browser editor on the same page can merge its draft right after our PUT (seen in practice:
    # a second, renamed copy of the section appeared 5 s later). Wait, then re-check the live page.
    time.sleep(int(spec.get('settle_seconds', 20)))
    after = api(f'/wiki/rest/api/content/{page}?expand=body.storage,version')
    storage = after['body']['storage']['value']
    problems = [f'{f.name} referenced {storage.count(chr(34).join(["ri:filename=", f.name, ""]))} times (expected 1)'
                for f in files if storage.count(f'ri:filename="{f.name}"') != 1]
    if after['version']['number'] != page_json['version']['number'] + 1:
        problems.append(f"page moved to version {after['version']['number']} after our save; someone else saved (open editor?)")
    if storage.count(f'>{html.escape(title)}</h2>') != 1:
        problems.append('section heading count != 1')
    for f in files:
        att = api(f'/wiki/rest/api/content/{page}/child/attachment?filename={f.name}')['results'][0]
        # /wiki/download/attachments/... redirects and drops auth; the REST download endpoint does not.
        remote = api(f'/wiki/rest/api/content/{page}/child/attachment/{att["id"]}/download', raw=True)
        if hashlib.sha256(remote).digest() != hashlib.sha256(f.read_bytes()).digest():
            problems.append(f'{f.name} differs from local file')
    print('version', after['version']['number'], '| problems:', problems or 'none')
    if problems:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
