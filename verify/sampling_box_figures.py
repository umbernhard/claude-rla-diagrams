"""Numbers set up by the figures in the early sections of the sampling page:
the 10-ballot count, the unmixed 40-ballot box, the 100-ballot shuffles and the
six-container manifest. Each is read from the page's own code, so the prose and
the figure can't drift apart."""
import re
from math import comb
from _lib import expect, expect_on_page, page_source, done

src = page_source('sampling.html')

# Counting ten ballots (zTitle / oTitle): "6 for Alice, 4 for Bob".
base = re.search(r"BASE = '([AB]+)'", src).group(1)
expect(len(base) == 10 and base.count('A') == 6 and base.count('B') == 4, 'the ten-ballot figure has 6 A and 4 B')

# Reading a box that hasn't been mixed (aTitle): 40 ballots, 22 Alice, 18 Bob.
p1 = re.search(r"P1 = '([AB]+)'", src).group(1)
p2 = re.search(r"P2 = '([AB]+)'", src).group(1)
box = p1 + p2
expect(len(box) == 40 and box.count('A') == 22 and box.count('B') == 18, 'unmixed box has 40 ballots, 22 A, 18 B')
expect_on_page('sampling.html', 'This box holds 40 ballots: 22 with a vote for Alice and 18 with a vote for Bob')
# "Read those same first 12 ballots in any other order ... still leaning toward Bob."
first = box[:12]
expect(first.count('B') > first.count('A'), f'first 12 ballots lean toward Bob ({first.count("A")} A, {first.count("B")} B)')
expect_on_page('sampling.html', 'first 12 ballots')

# A box of 100 (cTitle): "more than 10^28" orders of 60 Alice and 40 Bob.
orders = comb(100, 40)
print(f'orders of a 60-40 box of 100: {orders:.3e}')
expect(orders > 10 ** 28, 'a 60-40 box of 100 has more than 10^28 orders')
expect(orders < 10 ** 29, 'and 10^28 is the right power of ten for the bound')
expect_on_page('sampling.html', 'more than 1028, a 1 followed by 28 zeros')
expect_on_page('sampling.html', 'after all 100 every shuffle lands on exactly 60')

# Wrong manifest (wTitle): six containers, 170 ballots, Alice 88, Bob 82.
block = src[src.index('const BOXES = [\n'):]
block = block[:block.index('];')]
mixes = [(int(a), int(b)) for a, b in re.findall(r'mix\((\d+), (\d+)\)', block)]
a_tot = sum(a for a, _ in mixes)
b_tot = sum(b for _, b in mixes)
expect(len(re.findall(r"id: '", block)) == 6, 'six containers')
expect(a_tot + b_tot == 170, f'170 ballots in all (found {a_tot + b_tot})')
expect((a_tot, b_tot) == (88, 82), f'Alice 88, Bob 82 (found {a_tot}, {b_tot})')
expect_on_page('sampling.html', 'six containers and 170 ballots. Counting all of them gives Alice 88 votes and Bob 82')
done()
