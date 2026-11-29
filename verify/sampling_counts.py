"""Counting claims on the sampling page (sections s0-s1 and sF)."""
from math import comb
from _lib import expect, expect_on_page, done

# Six votes for Alice and four for Bob can be ordered C(10, 4) ways.
expect(comb(10, 4) == 210, 'a 6-4 election has 210 orders')
expect_on_page('sampling.html', 'can be put in 210 different orders')

# Orders that start with Alice: the other 9 ballots hold 5 Alice and 4 Bob.
expect(comb(9, 4) == 126, '126 orders start with Alice')
expect(comb(9, 3) == 84, '84 orders start with Bob')
expect(126 + 84 == 210, 'the two kinds of start cover every order')
expect_on_page('sampling.html', '126 of the 210 orders start with a vote for Alice and only 84')

# Four votes for Alice and two for Bob: C(6, 2) orders.
expect(comb(6, 2) == 15, 'a 4-2 election has 15 orders')
expect_on_page('sampling.html', 'There are 15, each equally likely')
done()
