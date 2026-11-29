#!/usr/bin/env python3
"""Mechanical checks for the site, against STANDARDS.md.

Static checks (no code from the repo runs, no network):
  refs      every citation has a reference, and every reference is in the bib
  reach     every cited reference links to its source; DOI-only links need a
            fulltext_note in the bib
  log       every citation has a complete, up-to-date citation-log entry
  concepts  every section is in notes/concepts.json, every concept is shown
            at least two ways, ids exist, interactives have controls
  author    (with a base) files and banners only the author may change
  reading   readability of changed prose (comments only)

--full adds:
  numbers   run each verify/*.py script; a non-zero exit fails
  smoke     load each page in headless Chrome, press every button and move
            every slider, and fail on JavaScript errors
--online adds:
  links     fetch every reference link and report broken ones

With --base DIR or --base-ref REF, issues that already exist in the base are
reported as existing debt and only new ones block. Exit status: 0 nothing
new blocks, 1 new blocking issues, 2 something needs the author, 3 usage error.

Usage: python3 tools/check.py [--root DIR] [--base DIR | --base-ref REF]
                               [--full] [--online] [--shots DIR] [--json]
       python3 tools/check.py --text PAGE | --init-log PAGE | --suggest-concepts PAGE
"""
import argparse, fnmatch, hashlib, html, json, os, re, subprocess, sys, tempfile
from dataclasses import dataclass, asdict
from html.parser import HTMLParser
from pathlib import Path

NOT_CONTENT = {'index.html', 'references.html'}
PROTECTED = ['STANDARDS.md', 'tools/*', 'verify/_lib.py', 'CLAUDE.md', '*/CLAUDE.md',
             '.claude/*', '*/.claude/*', '.mcp.json', '.github/*', '.gitattributes', '.gitmodules']
SKIP_SECTIONS = {'refs', 'notes'}          # section classes that aren't content
CONTROLS = ('button', 'input', 'select', 'textarea')
MARK = '\x00'                              # wraps citation keys inside extracted text
READING_GRADE = 10                         # high school
LONG_SENTENCE = 35


@dataclass
class Issue:
    check: str
    page: str
    ident: str
    severity: str    # block | comment | author
    message: str

    def key(self):
        return (self.check, self.page, self.ident)


# ---------------------------------------------------------------- parsing

class Section:
    def __init__(self, sid, kind, label):
        self.id, self.kind, self.label = sid, kind, label
        self.title = ''
        self.text = []
        self.controls = 0
        self.graphics = 0

    @property
    def body(self):
        return ''.join(self.text)


class PageParser(HTMLParser):
    BLOCK = {'p', 'li', 'h1', 'h2', 'h3', 'h4', 'div', 'figcaption', 'td', 'th', 'tr',
             'br', 'section', 'header', 'aside', 'ul', 'ol', 'table', 'caption', 'label'}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.sections, self.cur, self.skip, self.in_sup, self.in_h2 = [], None, 0, False, False
        self.in_banner, self.banner = 0, []
        self.n = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ('script', 'style', 'template'):
            self.skip += 1
            return
        if tag == 'aside' and 'disclaimer' in (a.get('class') or ''):
            self.in_banner = 1
        elif self.in_banner and tag not in ('br', 'img', 'input', 'hr'):
            self.in_banner += 1
        if tag in ('section', 'header') and self.cur is None:
            cls = (a.get('class') or '').split()
            kind = 'header' if tag == 'header' else next(
                (c for c in ('figure', 'prose', 'refs', 'notes') if c in cls), 'other')
            if 'notes' in cls:
                kind = 'notes'
            self.n += 1
            sid = 'header' if tag == 'header' else (
                a.get('aria-labelledby') or a.get('id') or
                ('label:' + a['aria-label'] if a.get('aria-label') else f'section-{self.n}'))
            self.cur = Section(sid, kind, a.get('aria-label', ''))
            self.cur_tag = tag
            return
        if self.cur is None:
            return
        if tag == 'h2' and not self.cur.title:
            self.in_h2 = True
        if tag == 'sup' and 'fn' in (a.get('class') or '') and a.get('data-ref'):
            self.cur.text.append(f"{MARK}{a['data-ref']}{MARK}")
            self.in_sup = True
        if tag in CONTROLS:
            self.cur.controls += 1
        if tag in ('svg', 'canvas'):
            self.cur.graphics += 1
        if tag in self.BLOCK:
            self.cur.text.append('\n\n')

    def handle_endtag(self, tag):
        if tag in ('script', 'style', 'template'):
            self.skip = max(0, self.skip - 1)
            return
        if self.in_banner:
            self.in_banner -= 1
        if self.cur is None:
            return
        if tag == 'sup':
            self.in_sup = False
        if tag == 'h2':
            self.in_h2 = False
        if tag in self.BLOCK:
            self.cur.text.append('\n\n')
        if tag == self.cur_tag:
            self.sections.append(self.cur)
            self.cur = None

    def handle_data(self, data):
        if self.skip:
            return
        if self.in_banner:
            self.banner.append(data)
        if self.cur is None or self.in_sup:
            return
        if self.in_h2:
            self.cur.title += data
        self.cur.text.append(data)


class Page:
    def __init__(self, root, name):
        self.name = name
        self.path = Path(root) / name
        self.src = self.path.read_text(encoding='utf-8')
        p = PageParser()
        p.feed(self.src)
        self.sections = p.sections
        self.banner = norm(''.join(p.banner))
        for s in self.sections:
            s.title = norm(s.title)
            # [[KEY]] placeholders count as citations
            s.text = [re.sub(r'\[\[([\w-]+)\]\]', lambda m: f'{MARK}{m.group(1)}{MARK}', s.body)]
        self.by_id = {s.id: s for s in self.sections}
        m = re.search(r'<section class="refs"[^>]*>(.*?)</section>', self.src, re.S)
        refs_html = m.group(1) if m else ''
        self.refs = {k: body for k, body in
                     re.findall(r'<li[^>]*data-ref="([\w-]+)"[^>]*>(.*?)</li>', refs_html, re.S)}

    def content_sections(self):
        return [s for s in self.sections if s.kind not in SKIP_SECTIONS]

    def citations(self):
        """Every citation occurrence: (key, claim sentence, section id)."""
        out = []
        for s in self.content_sections():
            for para in re.split(r'\n\s*\n', s.body):
                for sent in sentences(para):
                    keys = re.findall(f'{MARK}([\\w-]+){MARK}', sent)
                    claim = norm(re.sub(f'{MARK}[\\w-]+{MARK}', '', sent))
                    for k in dict.fromkeys(keys):
                        out.append((k, claim, s.id))
        return out

    def plain(self, s):
        return norm(re.sub(f'{MARK}[\\w-]+{MARK}', '', s.body))


def norm(t):
    return re.sub(r'\s+', ' ', t).strip()


BOUND = re.compile(r'[.!?…]["”’)\]]*(?:\s*' + MARK + r'[\w-]+' + MARK + r')*(?=\s+["“‘(\[]?[A-Z0-9])')


def sentences(para):
    out, start = [], 0
    for m in BOUND.finditer(para):
        out.append(para[start:m.end()])
        start = m.end()
    out.append(para[start:])
    return [s for s in (x.strip() for x in out) if s]


def claim_id(page, key, claim):
    return hashlib.sha1(f'{page}|{key}|{claim}'.encode()).hexdigest()[:12]


def content_pages(root):
    return sorted(p.name for p in Path(root).glob('*.html') if p.name not in NOT_CONTENT)


def load_json(path, default):
    try:
        return json.loads(Path(path).read_text(encoding='utf-8'))
    except FileNotFoundError:
        return default


# ---------------------------------------------------------------- static checks

def check_refs(page, bib, issues):
    cited = dict.fromkeys(k for k, _, _ in page.citations())
    for k in cited:
        if k not in page.refs:
            issues.append(Issue('refs', page.name, k, 'block',
                                f'citation [{k}] has no entry in the page\'s References list'))
    for k in page.refs:
        if k not in bib:
            issues.append(Issue('refs', page.name, k + ':bib', 'block',
                                f'reference "{k}" is not in bib/references.json'))
        if k not in cited:
            issues.append(Issue('refs', page.name, k + ':unused', 'comment',
                                f'reference "{k}" is listed but never cited (tools/refs.py drops it)'))


def links_in(body):
    return [h for h in re.findall(r'href="([^"]+)"', body) if not h.startswith('#')]


def is_doi(u):
    return re.match(r'https?://(dx\.)?doi\.org/', u) is not None


def check_reach(page, bib, issues):
    for k in dict.fromkeys(k for k, _, _ in page.citations()):
        body = page.refs.get(k)
        if body is None:
            continue
        links = links_in(body)
        e = bib.get(k, {})
        if not links:
            issues.append(Issue('reach', page.name, k, 'block',
                                f'reference "{k}" has no link to the source'))
        elif all(is_doi(u) for u in links) and not e.get('fulltext') and not e.get('fulltext_note'):
            issues.append(Issue('reach', page.name, k, 'block',
                                f'reference "{k}" links only to a DOI. Add an open full-text link, or '
                                f'record in the bib\'s "fulltext_note" that none exists and when you looked'))
        elif e.get('fulltext') and e['fulltext'] not in links:
            issues.append(Issue('reach', page.name, k + ':fulltext', 'block',
                                f'the bib has a full-text link for "{k}" but the page\'s reference doesn\'t use it'))


LOG_FIELDS = ('key', 'claim', 'where', 'excerpt', 'link')


def log_path(root, page):
    return Path(root) / 'notes' / 'citations' / (Path(page).stem + '.json')


def check_log(root, page, issues):
    log = load_json(log_path(root, page.name), {'entries': []})
    entries = log.get('entries', [])
    have = {(e.get('key'), norm(e.get('claim', ''))): e for e in entries}
    on_page = set()
    for k, claim, sid in page.citations():
        on_page.add((k, claim))
        e = have.get((k, claim))
        ident = claim_id(page.name, k, claim)
        if e is None:
            near = [x for (kk, x) in have if kk == k]
            hint = ' (an entry for this key has a different sentence: update its "claim")' if near else ''
            issues.append(Issue('log', page.name, ident, 'block',
                                f'no citation-log entry for [{k}] in {sid}: "{short(claim)}"{hint}'))
            continue
        missing = [f for f in LOG_FIELDS if not str(e.get(f, '')).strip()]
        if missing:
            issues.append(Issue('log', page.name, ident, 'block',
                                f'citation-log entry for [{k}] "{short(claim)}" is missing: {", ".join(missing)}'))
    for (k, claim) in have:
        if (k, claim) not in on_page:
            issues.append(Issue('log', page.name, 'stale:' + claim_id(page.name, k, claim), 'comment',
                                f'citation-log entry for [{k}] matches no sentence on the page; remove it: "{short(claim)}"'))


def short(t, n=90):
    return t if len(t) <= n else t[:n - 1] + '…'


def check_concepts(root, pages, issues):
    data = load_json(Path(root) / 'notes' / 'concepts.json', None)
    if data is None:
        for p in pages.values():
            issues.append(Issue('concepts', p.name, 'file', 'block', 'notes/concepts.json is missing'))
        return
    listed = data.get('pages', {})
    for name, page in pages.items():
        concepts = listed.get(name)
        if concepts is None:
            issues.append(Issue('concepts', name, 'page', 'block',
                                f'{name} is not in notes/concepts.json'))
            continue
        names = [c.get('concept', '') for c in concepts]
        used = set()
        for c in concepts:
            cname = c.get('concept', '?')
            modes = 0
            for mode, kinds in (('prose', ('prose', 'header')), ('visual', ('figure',)),
                                ('interactive', ('figure',))):
                ids = c.get(mode) or []
                modes += bool(ids)
                for sid in ids:
                    used.add(sid)
                    s = page.by_id.get(sid)
                    if s is None:
                        issues.append(Issue('concepts', name, f'{cname}:{sid}', 'block',
                                            f'concept "{cname}" lists {mode} section "{sid}", which isn\'t on the page'))
                    elif s.kind not in kinds:
                        issues.append(Issue('concepts', name, f'{cname}:{sid}:kind', 'block',
                                            f'concept "{cname}" lists "{sid}" as {mode}, but it is a {s.kind} section'))
                    elif mode == 'interactive' and not s.controls:
                        issues.append(Issue('concepts', name, f'{cname}:{sid}:controls', 'block',
                                            f'concept "{cname}" lists "{sid}" as interactive, but it has no controls'))
            if c.get('framing'):
                if c.get('visual') or c.get('interactive'):
                    issues.append(Issue('concepts', name, f'{cname}:framing', 'block',
                                        f'concept "{cname}" is marked framing but lists figures; framing is prose only'))
            elif modes < 2:
                cov, why = c.get('covered_by'), (c.get('reason') or '').strip()
                if not cov or not why:
                    issues.append(Issue('concepts', name, f'{cname}:modes', 'block',
                                        f'concept "{cname}" is presented {modes} way(s); add a visual or '
                                        f'interactive, or set "covered_by" and "reason"'))
                elif cov not in names:
                    issues.append(Issue('concepts', name, f'{cname}:covered_by', 'block',
                                        f'concept "{cname}" is covered_by "{cov}", which isn\'t a concept on this page'))
        for s in page.content_sections():
            if s.id not in used:
                issues.append(Issue('concepts', name, f'unlisted:{s.id}', 'block',
                                    f'section "{s.id}" ({s.kind}: "{short(s.title or s.label or page.plain(s), 60)}") '
                                    f'is in no concept in notes/concepts.json'))
        dupes = {n for n in names if names.count(n) > 1}
        for d in dupes:
            issues.append(Issue('concepts', name, f'dupe:{d}', 'block', f'concept "{d}" is listed twice'))


def syllables(word):
    w = re.sub(r'[^a-z]', '', word.lower())
    if not w:
        return 0
    groups = re.findall(r'[aeiouy]+', w)
    n = len(groups)
    if w.endswith('e') and not w.endswith(('le', 'ee')) and n > 1:
        n -= 1
    return max(1, n)


def check_reading(page, issues):
    for s in page.content_sections():
        if s.kind not in ('prose', 'header'):
            continue
        text = page.plain(s)
        sents = [x for p in re.split(r'\n\s*\n', s.body) for x in sentences(p)]
        sents = [norm(re.sub(f'{MARK}[\\w-]+{MARK}', '', x)) for x in sents]
        sents = [x for x in sents if len(x.split()) > 2]
        words = text.split()
        if len(words) < 40 or not sents:
            continue
        syl = sum(syllables(w) for w in words)
        grade = 0.39 * len(words) / len(sents) + 11.8 * syl / len(words) - 15.59
        h = hashlib.sha1(text.encode()).hexdigest()[:8]
        if grade > READING_GRADE:
            issues.append(Issue('reading', page.name, f'{s.id}:{h}', 'comment',
                                f'section "{s.id}" reads at about grade {grade:.1f} (target {READING_GRADE} or below)'))
        for x in sents:
            if len(x.split()) > LONG_SENTENCE:
                issues.append(Issue('reading', page.name, f'{s.id}:long:{hashlib.sha1(x.encode()).hexdigest()[:8]}',
                                    'comment', f'{len(x.split())}-word sentence in "{s.id}": "{short(x, 80)}"'))


def tree_files(root):
    root = Path(root)
    out = {}
    for p in root.rglob('*'):
        rel = p.relative_to(root).as_posix()
        if rel.split('/')[0] in ('.git', 'node_modules', '__pycache__') or '/__pycache__/' in rel or p.is_dir():
            continue
        out[rel] = hashlib.sha1(p.read_bytes()).hexdigest()
    return out


def changed_files(base, head):
    a, b = tree_files(base), tree_files(head)
    return sorted(f for f in set(a) | set(b) if a.get(f) != b.get(f))


def check_author(base, head, changed, issues):
    for f in changed:
        if any(fnmatch.fnmatch(f, pat) for pat in PROTECTED):
            issues.append(Issue('author', f, 'file', 'author', f'{f} changed; only the author may change it'))
    for name in content_pages(head):
        if (Path(base) / name).exists():
            if Page(base, name).banner != Page(head, name).banner:
                issues.append(Issue('author', name, 'banner', 'author',
                                    'the "under construction" banner changed; only the author may change it'))


# ---------------------------------------------------------------- full checks

def check_numbers(root, issues):
    scripts = sorted(p for p in (Path(root) / 'verify').glob('*.py') if not p.name.startswith('_'))
    for s in scripts:
        try:
            r = subprocess.run([sys.executable, str(s)], cwd=root, capture_output=True, text=True, timeout=600)
            ok, out = r.returncode == 0, (r.stdout + r.stderr).strip()
        except subprocess.TimeoutExpired:
            ok, out = False, 'timed out after 600 s'
        if not ok:
            tail = ' | '.join(out.splitlines()[-4:])
            issues.append(Issue('numbers', s.name, 'fail', 'block', f'verify/{s.name} failed: {tail}'))


SMOKE_JS_SLIDERS = """
els => { for (const el of els) { try {
  for (const v of [el.min || 0, el.max || 100, el.defaultValue]) {
    el.value = v; el.dispatchEvent(new Event('input', {bubbles: true}));
    el.dispatchEvent(new Event('change', {bubbles: true})); }
} catch (e) { console.error('slider: ' + e); } } }
"""


def check_smoke(root, pages, issues, shots=None):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        for name in pages:
            issues.append(Issue('smoke', name, 'unavailable', 'block',
                                'smoke test could not run: pip install playwright && playwright install chromium'))
        return
    exe = os.environ.get('RLA_CHROME')
    with sync_playwright() as pw:
        try:
            browser = pw.chromium.launch(executable_path=exe) if exe else pw.chromium.launch()
        except Exception as e:
            for name in pages:
                issues.append(Issue('smoke', name, 'unavailable', 'block', f'smoke test could not start a browser: {short(str(e), 120)}'))
            return
        for name in pages:
            errors = []
            for width, label in ((1200, 'desktop'), (390, 'phone')):
                ctx = browser.new_context(viewport={'width': width, 'height': 900})
                page = ctx.new_page()
                # only local files: block fonts and other network requests
                page.route('**/*', lambda r: r.continue_() if r.request.url.startswith('file:') else r.abort())
                page.on('pageerror', lambda e, l=label: errors.append(f'{l}: {e}'))
                page.on('console', lambda m, l=label: errors.append(f'{l}: console: {m.text}')
                        if m.type == 'error' and 'net::ERR_FAILED' not in m.text
                        and 'Failed to load resource' not in m.text else None)
                try:
                    page.goto((Path(root) / name).resolve().as_uri(), wait_until='load', timeout=30000)
                    page.wait_for_timeout(500)
                    if label == 'desktop' and shots:
                        d = Path(shots) / Path(name).stem
                        d.mkdir(parents=True, exist_ok=True)
                        for i, sec in enumerate(page.locator('section.figure').all()):
                            try:
                                sec.screenshot(path=str(d / f'{i:02d}-{sec.get_attribute("aria-labelledby") or i}.png'), timeout=10000)
                            except Exception:
                                pass
                    page.locator('input[type=range]').evaluate_all(SMOKE_JS_SLIDERS)
                    for b in page.locator('button:visible').all():
                        try:
                            if b.is_enabled():
                                b.click(timeout=2000)
                                page.wait_for_timeout(60)
                        except Exception:
                            pass  # hidden or replaced mid-run; not an error in itself
                    page.wait_for_timeout(800)
                    if label == 'phone':
                        over = page.evaluate('document.documentElement.scrollWidth - window.innerWidth')
                        if over > 4:
                            issues.append(Issue('smoke', name, 'phone-width', 'comment',
                                                f'page is {over}px wider than a 390px phone screen'))
                except Exception as e:
                    errors.append(f'{label}: could not load: {short(str(e), 160)}')
                ctx.close()
            seen = {}
            for e in errors:
                label, _, msg = e.partition(': ')
                ident = re.sub(r'(:\d+)+|\d+', '#', msg)[:160]
                seen.setdefault(ident, [msg, []])[1].append(label)
            for ident, (msg, labels) in seen.items():
                issues.append(Issue('smoke', name, ident, 'block',
                                    f'JavaScript error ({", ".join(dict.fromkeys(labels))}): {short(msg, 220)}'))
        browser.close()


def check_links(root, pages, bib, issues):
    import urllib.request, urllib.error
    seen = {}
    for name, page in pages.items():
        for k, body in page.refs.items():
            for u in links_in(body):
                if not u.startswith('http'):
                    continue
                if u not in seen:
                    req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (rla-site link check)'})
                    try:
                        with urllib.request.urlopen(req, timeout=30) as r:
                            seen[u] = (r.status, '')
                    except urllib.error.HTTPError as e:
                        seen[u] = (e.code, '')
                    except Exception as e:
                        seen[u] = (0, short(str(e), 80))
                code, err = seen[u]
                if code in (404, 410) or code == 0:
                    issues.append(Issue('links', name, f'{k}:{u}', 'block',
                                        f'reference "{k}" link is broken ({code or err}): {u}'))
                elif code >= 400:
                    issues.append(Issue('links', name, f'{k}:{u}', 'comment',
                                        f'reference "{k}" link returned {code} to the checker; open it by hand: {u}'))


# ---------------------------------------------------------------- driver

def run_checks(root, base=None, full=False, online=False, shots=None, smoke_pages=None):
    root = Path(root)
    bib = {e['key']: e for e in load_json(root / 'bib/references.json', {'entries': []})['entries']}
    names = content_pages(root)
    pages = {n: Page(root, n) for n in names}
    issues = []
    for p in pages.values():
        check_refs(p, bib, issues)
        check_reach(p, bib, issues)
        check_log(root, p, issues)
        check_reading(p, issues)
    check_concepts(root, pages, issues)
    if full:
        check_numbers(root, issues)
        check_smoke(root, [n for n in names if smoke_pages is None or n in smoke_pages], issues, shots)
    if online:
        check_links(root, pages, bib, issues)
    return pages, issues


def to_verify(root, base, pages):
    """Citations QA must check by hand: new sentences, or new or changed log entries."""
    out = []
    for name, page in pages.items():
        new_log = {(e.get('key'), norm(e.get('claim', ''))): e
                   for e in load_json(log_path(root, name), {'entries': []}).get('entries', [])}
        old_log, old_cites = {}, set()
        if base and (Path(base) / name).exists():
            old_log = {(e.get('key'), norm(e.get('claim', ''))): e
                       for e in load_json(log_path(base, name), {'entries': []}).get('entries', [])}
            old_cites = {(k, c) for k, c, _ in Page(base, name).citations()}
        for k, claim, sid in page.citations():
            e = new_log.get((k, claim))
            complete = e is not None and all(str(e.get(f, '')).strip() for f in LOG_FIELDS)
            new_sentence = (k, claim) not in old_cites
            changed_entry = complete and e != old_log.get((k, claim))
            if base is None or new_sentence or changed_entry:
                item = {'id': claim_id(name, k, claim), 'page': name, 'section': sid, 'key': k, 'claim': claim}
                if e:
                    item.update({f: e.get(f, '') for f in ('where', 'excerpt', 'link')})
                out.append(item)
    return out


def materialize(root, ref):
    import atexit, shutil
    d = tempfile.mkdtemp(prefix='check-base-')
    atexit.register(shutil.rmtree, d, True)
    arc = subprocess.run(['git', '-C', str(root), 'archive', ref], capture_output=True, check=True).stdout
    subprocess.run(['tar', '-x', '-C', d], input=arc, check=True)
    return d


def main():
    import signal
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--root', default=str(Path(__file__).resolve().parent.parent))
    ap.add_argument('--base', help='directory holding the version to compare against')
    ap.add_argument('--base-ref', help='git ref to compare against, e.g. origin/main')
    ap.add_argument('--full', action='store_true', help='also run verify/ scripts and the browser smoke test')
    ap.add_argument('--online', action='store_true', help='also fetch every reference link')
    ap.add_argument('--shots', help='save a screenshot of each figure here (with --full)')
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--all', action='store_true', help='list existing issues too, not just counts')
    ap.add_argument('--text', metavar='PAGE')
    ap.add_argument('--init-log', metavar='PAGE')
    ap.add_argument('--suggest-concepts', metavar='PAGE')
    a = ap.parse_args()
    root = Path(a.root).resolve()

    if a.text:
        return print_text(Page(root, a.text))
    if a.init_log:
        return init_log(root, Page(root, a.init_log))
    if a.suggest_concepts:
        return suggest_concepts(root, Page(root, a.suggest_concepts))

    base = a.base
    if a.base_ref:
        base = materialize(root, a.base_ref)
    changed = changed_files(base, root) if base else None
    # pages are self-contained, so only pages that changed can gain new browser errors
    smoke_pages = None if changed is None else {f for f in changed if f.endswith('.html')}
    pages, issues = run_checks(root, base, a.full, a.online, a.shots, smoke_pages)
    if base:
        _, old = run_checks(base, None, a.full, a.online, None, smoke_pages)
        old_keys = {i.key() for i in old}
        check_author(base, root, changed, issues)
        new = [i for i in issues if i.key() not in old_keys]
        existing = [i for i in issues if i.key() in old_keys]
    else:
        new, existing = issues, []
    verify = to_verify(root, base, pages)
    blocking = [i for i in new if i.severity == 'block']
    author = [i for i in new if i.severity == 'author']
    status = 2 if author else 1 if blocking else 0

    if a.json:
        print(json.dumps({'status': ['ok', 'blocked', 'needs_author'][status],
                          'changed_files': changed,
                          'new': [asdict(i) for i in new],
                          'existing': [asdict(i) for i in existing],
                          'citations_to_verify': verify}, indent=1))
    else:
        report(new, existing, verify, base, a.all, changed)
    return status


def report(new, existing, verify, base, show_all, changed):
    groups = [('NEEDS THE AUTHOR', [i for i in new if i.severity == 'author']),
              ('BLOCKING' + (' (new in this branch)' if base else ''), [i for i in new if i.severity == 'block']),
              ('COMMENTS' + (' (new in this branch)' if base else ''), [i for i in new if i.severity == 'comment'])]
    if changed is not None:
        print(f'Changed files: {", ".join(changed) or "none"}\n')
    for title, items in groups:
        if items:
            print(f'{title}: {len(items)}')
            for i in items:
                print(f'  [{i.check}] {i.page}: {i.message}')
            print()
    if existing:
        counts = {}
        for i in existing:
            counts[(i.check, i.severity)] = counts.get((i.check, i.severity), 0) + 1
        print(f'EXISTING (already in the base, not caused by this branch): {len(existing)}')
        print('  ' + ', '.join(f'{c} {s}: {n}' for (c, s), n in sorted(counts.items())))
        if show_all:
            for i in existing:
                print(f'  [{i.check}] {i.page}: {i.message}')
        print()
    label = 'CITATIONS QA MUST CHECK BY HAND' if base else 'CITATIONS (no base given, so all of them)'
    print(f'{label}: {len(verify)}')
    for v in verify[:200]:
        print(f'  {v["id"]} {v["page"]} [{v["key"]}] "{short(v["claim"], 80)}"')
    if not any(items for _, items in groups):
        print('\nNothing new blocks.' if base else '\nNo issues.')


def print_text(page):
    for s in page.sections:
        if s.kind in SKIP_SECTIONS:
            continue
        head = s.title or s.label or s.id
        if s.kind == 'figure':
            print(f'\n[FIGURE {s.id}: {head}. {s.controls} control(s); readers can '
                  f'{"interact with it" if s.controls else "only look at it"}. Text inside the figure:]')
        else:
            print(f'\n## {head}' if s.kind != 'header' else '')
        for para in re.split(r'\n\s*\n', s.body):
            t = norm(re.sub(f'{MARK}([\\w-]+){MARK}', r'[cite: \1]', para))
            if t and t != (s.title or ''):
                print(('    ' if s.kind == 'figure' else '') + t)
    return 0


def init_log(root, page):
    path = log_path(root, page.name)
    log = load_json(path, {'page': page.name, 'entries': []})
    have = {(e['key'], norm(e['claim'])) for e in log['entries']}
    added = 0
    for k, claim, sid in page.citations():
        if (k, claim) not in have:
            log['entries'].append({'key': k, 'claim': claim, 'where': '', 'excerpt': '', 'link': ''})
            have.add((k, claim))
            added += 1
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(log, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    print(f'{path.relative_to(root)}: added {added} empty entries; fill in where, excerpt and link')
    return 0


def suggest_concepts(root, page):
    data = load_json(Path(root) / 'notes/concepts.json', {'pages': {}})
    used = {sid for c in data.get('pages', {}).get(page.name, [])
            for m in ('prose', 'visual', 'interactive') for sid in c.get(m) or []}
    out, cur = [], None
    for s in page.content_sections():
        if s.id in used:
            continue
        if s.kind in ('prose', 'header') and (s.title or cur is None):
            cur = {'concept': s.title or s.label or 'Introduction', 'prose': [s.id], 'visual': [], 'interactive': []}
            out.append(cur)
        elif s.kind in ('prose', 'header'):
            cur['prose'].append(s.id)
        else:
            if cur is None:
                cur = {'concept': s.title, 'prose': [], 'visual': [], 'interactive': []}
                out.append(cur)
            cur['visual'].append(s.id)
            if s.controls:
                cur['interactive'].append(s.id)
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
