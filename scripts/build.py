"""Build the Rose portal pages from a snapshot of the Claude dashboards.

Usage: python3 scripts/build.py <snapshot folder>

The snapshot folder holds:
  rose_index.html      files/index.html text of the Rose Client Dashboard artifact
  rose_data.json       {"data": {<dataset id>: <raw file content>}, "checks": {<task key>: {"done":..,"doneAt":..}}}
                       raw content = the parsed JSON file, or for CSV a list of row dicts
  producer_index.html  files/index.html text of the Rose Producer Report artifact
  producer_data.json   {"data": {"producers": [...rows], "lines": [...rows]}}

Writes rose-fqsnsolqpisoaaiogrcg.html and producer-report.html at the repo root.
Library downloads must already be saved as files/<blob id>.<ext>; their downloadUrl
"/_blob/<id>" is rewritten to "files/<id>.<ext>".
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SNAP = sys.argv[1]
HEAD = open(os.path.join(ROOT, 'scripts', 'template_head.html'), encoding='utf-8').read()
PRODUCER_ARTIFACT = 'https://claude.ai/artifact/AaDX23aAqhXraiBZNHG9To'


def read(name):
    return open(os.path.join(SNAP, name), encoding='utf-8').read()


def body(text):
    # drop the runtime-only meta tag; everything else is the page's own markup and code
    return re.sub(r'^\s*<meta name="dash-one-writer">\s*', '', text)


def page(title, data, index_text):
    blob = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
    head = HEAD.replace('{{TITLE}}', title).replace('{{DATA}}', blob)
    return head + body(index_text).rstrip() + '\n<script>dash._runAll();</script></div></body></html>\n'


# Rose Client Dashboard
rose = json.loads(read('rose_data.json'))
lib = rose['data'].get('library')
missing = []
if isinstance(lib, dict):
    for f in lib.get('files', []):
        u = str(f.get('downloadUrl') or '')
        m = re.fullmatch(r'/_blob/([0-9a-f]{32})', u)
        if m:
            local = 'files/%s.%s' % (m.group(1), f.get('ext') or 'bin')
            if os.path.exists(os.path.join(ROOT, local)):
                f['downloadUrl'] = local
            else:
                missing.append(f.get('title'))
                f['downloadUrl'] = ''
rose_index = read('rose_index.html').replace(PRODUCER_ARTIFACT, 'producer-report.html')
rose_index = rose_index.replace('href="producer-report.html" target="_blank" rel="noopener"', 'href="producer-report.html"')
open(os.path.join(ROOT, 'rose-fqsnsolqpisoaaiogrcg.html'), 'w', encoding='utf-8').write(
    page('Rose Insurance Dashboard', rose, rose_index))

# Rose Producer Report
prod = json.loads(read('producer_data.json'))
prod_index = read('producer_index.html').replace(
    '<p class="pr-sub">New business by producer',
    '<p class="pr-sub"><a href="./" style="color:inherit">&larr; Back to Client Dashboard</a> · New business by producer', 1)
open(os.path.join(ROOT, 'producer-report.html'), 'w', encoding='utf-8').write(
    page('Rose Insurance Producer Report', prod, prod_index))

# remove downloads no longer referenced
used = set()
if isinstance(lib, dict):
    used = {os.path.basename(f['downloadUrl']) for f in lib.get('files', []) if str(f.get('downloadUrl', '')).startswith('files/')}
fdir = os.path.join(ROOT, 'files')
if os.path.isdir(fdir):
    for n in os.listdir(fdir):
        if n not in used:
            os.remove(os.path.join(fdir, n))

print('built; library files missing a local copy:', missing or 'none')
