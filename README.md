# Crack 128 Big Numbers

A fast pure-Python (standard library only) integer factorer for numbers up to 2^62 - 1.

`main.py` reads `/input/<id>.in` (N, then N integers) and writes `/output/<id>.out`:
one line per number with its prime factors in non-decreasing order.

Method:

- trial division by the primes below 1000 via a single gcd with their product
- deterministic Miller-Rabin (base sets proven for each range below 2^64)
- perfect-square check, then Pollard's rho with Brent's cycle search and batched gcds

SPDX-License-Identifier: MIT
