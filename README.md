[![make.fun · u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)
[![rank](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/Anggit98tkj/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/rank.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)
[![reward](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/Anggit98tkj/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/reward.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)

# Divisor Sum Sprint: Fastest Python

Entry for the make.fun bounty
[u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3):
given up to 128 integers up to 2^62 - 1, write sigma(X), the sum of all
positive divisors of each, one per line.

## Approach

`main.py` (standard library only) reads the single input file from
`MAKEFUN_INPUT_DIR` (falling back to `/input`) and writes the matching
`.out` file to `MAKEFUN_OUTPUT_DIR` (falling back to `/output`). Repeated
inputs are answered from a cache. Each number is factored, and sigma is
the product over prime powers of `(p^(e+1) - 1) / (p - 1)`, computed in
exact integer arithmetic.

Factoring is layered so the expensive machinery only runs when needed:

- The power of two is stripped with a single low-bit operation, then
  trial division by the odd primes up to 31.
- One gcd against the product of the odd primes from 37 to 997 decides
  whether trial division by those primes can find anything; for primes
  and products of large primes it cannot, so that loop is skipped
  entirely. When the gcd is nontrivial, trial division runs as usual.
- Perfect squares are spotted with `math.isqrt` and perfect cubes with
  a floating cube root that is corrected and verified exactly, so prime
  squares and cubes never reach Pollard's rho.
- Primality is a deterministic Miller-Rabin test: bases 2, 7, 61 below
  4,759,123,141, and the seven bases known to decide every integer
  below 2^64 above that. Strong pseudoprimes and Carmichael numbers are
  therefore judged correctly.
- Remaining composites are split with Pollard's rho in Brent's form,
  batching 64 steps per gcd, with the inner loops unrolled 32 steps at
  a time. A zero difference stays in the batch product, so a polynomial
  whose cycle closes without a factor (x^2 + 1 from 2 does this on some
  inputs) is detected by the backtrack and retried deterministically
  with the next constant and start; a generous step cap does the same
  for an unlucky polynomial. Every split part is rechecked, never
  assumed prime.

## Local checks

All four public examples match their reference outputs. Sigma was also
checked against a divisor sieve for every n from 2 to 30,000, the
primality test against a sieve over the same range, and against
constructed cases with known factorisations: products of two 31-bit
primes, 62-bit primes, p^2 q, prime cubes, squares of semiprimes, and
products of three primes, plus the hard numbers named in the brief
(strong pseudoprimes, 561, 3561553, 2^62 - 1, 2^61 - 1, 2^62 - 57,
3^39, and others). On this machine each public example, interpreter
start included, ran in roughly 0.06 to 0.18 seconds against the
1.4 second cap.
