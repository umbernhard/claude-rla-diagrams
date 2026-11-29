"""Helpers for verify/ scripts. Only the author changes this file.

A verify script recomputes numbers a page states and checks the page states
them. Run it from the repo root; exit status 0 means every check passed.

    from _lib import page_text, expect, expect_on_page, done
    from math import comb
    expect(comb(10, 4) == 210, '6-4 election has 210 orders')
    expect_on_page('sampling.html', 'All 210 orders')
    done()
"""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import check  # noqa: E402

_failures = []
_passes = 0


def page_text(page):
    """Visible text of a page: no scripts, citations removed, whitespace collapsed.
    Text that a page's JavaScript writes at run time is not included."""
    p = check.Page(ROOT, page)
    return ' '.join(p.plain(s) for s in p.sections)


def page_source(page):
    """Raw HTML, scripts included, for checking constants in the code."""
    return (ROOT / page).read_text(encoding='utf-8')


def expect(ok, what):
    global _passes
    if ok:
        _passes += 1
    else:
        _failures.append(what)
        print(f'FAIL: {what}')


def expect_on_page(page, phrase, source=False):
    """The phrase appears on the page (whitespace-insensitive)."""
    text = page_source(page) if source else page_text(page)
    norm = lambda t: re.sub(r'\s+', ' ', t)
    expect(norm(phrase) in norm(text), f'{page} says "{phrase}"')


def done():
    name = Path(sys.argv[0]).name
    if _failures:
        print(f'{name}: {len(_failures)} failed, {_passes} passed')
        sys.exit(1)
    print(f'{name}: {_passes} checks passed')
