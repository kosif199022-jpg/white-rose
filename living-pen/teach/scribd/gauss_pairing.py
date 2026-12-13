#!/usr/bin/env python3
"""
gauss_pairing.py — The Gauss anecdote, verified by code.

EPSM Unit 3: as a schoolboy, Carl Friedrich Gauss (1777-1855) was set
the punishment task of adding 1 + 2 + ... + 100. He answered 5,050
within seconds by pairing numbers from opposite ends:
    1 + 100 = 101,  2 + 99 = 101,  3 + 98 = 101, ...
50 pairs x 101 = 5,050. The lesson: reframe the problem instead of
grinding through it step by step (lateral move inside a linear task).

Run:  python3 gauss_pairing.py
"""


def gauss_sum(n):
    """Sum 1..n by pairing ends — returns (total, pairs list)."""
    pairs = [(i, n + 1 - i) for i in range(1, n // 2 + 1)]
    total = sum(a + b for a, b in pairs)
    if n % 2:  # odd n: the middle number is unpaired
        total += (n + 1) // 2
    return total, pairs


def formula_sum(n):
    return n * (n + 1) // 2


if __name__ == "__main__":
    for n in (10, 100, 1000):
        total, pairs = gauss_sum(n)
        brute = sum(range(1, n + 1))
        assert total == brute == formula_sum(n), (n, total, brute)
        print(f"1..{n}: {len(pairs)} pairs of {pairs[0][0] + pairs[0][1]}"
              f" -> {total}  (brute-force check: {brute})  PASS")
    print("\nFirst five pairings for 1..100:",
          gauss_sum(100)[1][:5])
    print("Gauss's answer 5,050 confirmed by three independent methods:")
    print("  pairing, brute-force sum, and n(n+1)/2.")
