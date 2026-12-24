#!/usr/bin/env python3
"""Remove client names and house/unit numbers from shared home value reports, and rebuild their PDFs.

This repository is PUBLIC. Run before every commit that adds or changes r/:
    python3 tools/mask_reports.py          # fix every report that still shows them
    python3 tools/mask_reports.py --check  # exit 1 if any report still shows them
Needs: pip install playwright, and Google Chrome or Chromium.
"""
import glob, html, os, re, shutil, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def street(a):
    a = re.sub(r'\s*(#\s*\S+|(?:Unit|Suite|Apt|Penthouse|PH)\s*\w+)', '', a, flags=re.I)
    return re.sub(r'^\s*\d+\w?(?:[-/]\d+\w?)?\s+', '', a).strip()

def needs(s):
    return 'Prepared for<b>Homeowner</b>' not in s

def mask(s):
    p = re.search(r'Property<b>(.*?)</b>', s); h = re.search(r'<h1>(.*?)</h1>', s)
    head, _, city = p.group(1).partition(','); st = street(head)
    s = s.replace(p.group(0), f'Property<b>{st}{"," + city if city else ""}</b>', 1)
    s = s.replace(h.group(0), f'<h1>Your home on {st}</h1>', 1)
    s = re.sub(r'<title>.*?</title>', lambda m: f'<title>{st} · Home Value Report | John Kim Realtor</title>', s, count=1)
    s = re.sub(r'(Prepared for<b>).*?(</b>)', r'\1Homeowner\2', s, count=1)
    s = s.replace(head + ',', st + ',')          # the home itself listed among the comparables
    d = re.search(r'data as of ([A-Z][a-z]+ \d+, \d{4})', s)
    return s.replace('{DATE}', d.group(1)) if d else s

def main():
    todo = [f for f in sorted(glob.glob(ROOT + '/r/*/index.html')) if needs(open(f, encoding='utf-8').read())]
    if '--check' in sys.argv:
        print(len(todo), 'reports still show client details'); sys.exit(bool(todo))
    if not todo: print('nothing to do'); return
    from playwright.sync_api import sync_playwright
    exe = next((x for x in map(shutil.which, ('google-chrome', 'chromium', 'chromium-browser')) if x), None)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=exe, args=['--no-sandbox']); g = b.new_page(viewport={'width': 820, 'height': 900})
        for f in todo:
            s = mask(open(f, encoding='utf-8').read()); open(f, 'w', encoding='utf-8').write(s)
            g.set_content(re.sub(r'<link[^>]*fonts\.googleapis[^>]*>', '', s), wait_until='load')
            H = g.evaluate('document.documentElement.scrollHeight') + 4
            g.pdf(path=os.path.dirname(f) + '/report.pdf', width='820px', height=f'{H}px', print_background=True,
                  margin=dict(top='0', bottom='0', left='0', right='0'))
        b.close()
    print('masked', len(todo))
if __name__ == '__main__': main()
