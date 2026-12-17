import os
from math import gcd, isqrt


def _small_primes(limit=1000):
    sieve = bytearray(b"\x01") * (limit + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, isqrt(limit) + 1):
        if sieve[i]:
            sieve[i * i:limit + 1:i] = b"\x00" * ((limit - i * i) // i + 1)
    return [i for i in range(3, limit + 1, 2) if sieve[i]]


_SMALL = _small_primes()
_TINY = [p for p in _SMALL if p <= 31]
_REST = [p for p in _SMALL if p > 31]
# Product of the odd primes from 37 to 997.  One gcd against it (done in
# C on a ~1300-bit integer) tells whether trial division by those primes
# can find anything at all; for primes and products of large primes it
# almost always cannot, and the whole loop is skipped.
_REST_PRODUCT = 1
for _p in _REST:
    _REST_PRODUCT *= _p

# Deterministic Miller-Rabin bases for every integer below 2**64.
_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
# Below this bound the three bases 2, 7, 61 already decide primality.
_BASES_SMALL = (2, 7, 61)
_SMALL_LIMIT = 4759123141


def _is_prime(n):
    if n < 2:
        return False
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    bases = _BASES_SMALL if n < _SMALL_LIMIT else _BASES
    for a in bases:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _pollard(n):
    """Return a nontrivial factor of composite odd n (Brent's rho).

    The two inner loops are unrolled 32 steps at a time; that measured
    a few percent faster than a plain for loop on semiprimes near 2**62.
    """
    if n % 2 == 0:
        return 2
    c = 1
    while True:
        y = 1 + c
        r = 1
        q = 1
        g = 1
        restart = False
        x = ys = 0
        while g == 1:
            x = y
            left = r
            while left >= 32:
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                left -= 32
            for _ in range(left):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                take = 64 if r - k > 64 else r - k
                left = take
                while left >= 32:
                    # A zero diff must stay in the product: it drives q
                    # to 0, so gcd(q, n) == n and the backtrack below
                    # reports the closed cycle (x**2 + 1 from 2 does
                    # this on some inputs) instead of looping forever.
                    y = (y * y + c) % n; q = (q * (x - y)) % n
                    y = (y * y + c) % n; q = (q * (x - y)) % n
                    y = (y * y + c) % n; q = (q * (x - y)) % n
                    y = (y * y + c) % n; q = (q * (x - y)) % n
                    y = (y * y + c) % n; q = (q * (x - y)) % n
                    y = (y * y + c) % n; q = (q * (x - y)) % n
                    y = (y * y + c) % n; q = (q * (x - y)) % n
                    y = (y * y + c) % n; q = (q * (x - y)) % n
                    y = (y * y + c) % n; q = (q * (x - y)) % n
                    y = (y * y + c) % n; q = (q * (x - y)) % n
                    y = (y * y + c) % n; q = (q * (x - y)) % n
                    y = (y * y + c) % n; q = (q * (x - y)) % n
                    y = (y * y + c) % n; q = (q * (x - y)) % n
                    y = (y * y + c) % n; q = (q * (x - y)) % n
                    y = (y * y + c) % n; q = (q * (x - y)) % n
                    y = (y * y + c) % n; q = (q * (x - y)) % n
                    y = (y * y + c) % n; q = (q * (x - y)) % n
                    y = (y * y + c) % n; q = (q * (x - y)) % n
                    y = (y * y + c) % n; q = (q * (x - y)) % n
                    y = (y * y + c) % n; q = (q * (x - y)) % n
                    y = (y * y + c) % n; q = (q * (x - y)) % n
                    y = (y * y + c) % n; q = (q * (x - y)) % n
                    y = (y * y + c) % n; q = (q * (x - y)) % n
                    y = (y * y + c) % n; q = (q * (x - y)) % n
                    y = (y * y + c) % n; q = (q * (x - y)) % n
                    y = (y * y + c) % n; q = (q * (x - y)) % n
                    y = (y * y + c) % n; q = (q * (x - y)) % n
                    y = (y * y + c) % n; q = (q * (x - y)) % n
                    y = (y * y + c) % n; q = (q * (x - y)) % n
                    y = (y * y + c) % n; q = (q * (x - y)) % n
                    y = (y * y + c) % n; q = (q * (x - y)) % n
                    y = (y * y + c) % n; q = (q * (x - y)) % n
                    left -= 32
                for _ in range(left):
                    y = (y * y + c) % n
                    q = (q * (x - y)) % n
                g = gcd(q, n)
                k += take
            r <<= 1
            if r > 1 << 22 and g == 1:
                # Far past the expected collision point for a factor
                # below 2**31; abandon this polynomial and retry.
                restart = True
                break
        if restart:
            c += 1
            continue
        if g == n:
            # Backtrack through the last batch one step at a time.
            g = 1
            for _ in range(1 << 20):
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
                if g != 1:
                    break
            else:
                g = n
            if g == n:
                # This polynomial/start pair closed without a factor;
                # retry deterministically with the next constant.
                c += 1
                continue
        return g


def _factor_hard(n, counts):
    """Factor n, which has no prime factor below 1000, into counts."""
    stack = [n]
    while stack:
        m = stack.pop()
        if m == 1:
            continue
        root = isqrt(m)
        if root * root == m:
            sub = {}
            _factor_all(root, sub)
            for p, e in sub.items():
                counts[p] = counts.get(p, 0) + 2 * e
            continue
        # Perfect cubes (prime cubes in particular) are far cheaper to
        # spot with a floating cube root, corrected exactly, than with
        # rho.  The float only proposes a candidate; equality is exact.
        r = int(round(m ** (1.0 / 3.0)))
        if r > 1:
            cube = r * r * r
            while cube < m:
                r += 1
                cube = r * r * r
            while cube > m:
                r -= 1
                cube = r * r * r
            if cube == m:
                sub = {}
                _factor_all(r, sub)
                for p, e in sub.items():
                    counts[p] = counts.get(p, 0) + 3 * e
                continue
        if _is_prime(m):
            counts[m] = counts.get(m, 0) + 1
            continue
        d = _pollard(m)
        stack.append(d)
        stack.append(m // d)


def _factor_all(n, counts):
    """Add the full prime factorisation of n (> 1) into counts."""
    low = n & -n
    if low > 1:
        counts[2] = counts.get(2, 0) + low.bit_length() - 1
        n //= low
        if n == 1:
            return
    for p in _TINY:
        if p * p > n:
            break
        if n % p == 0:
            e = 0
            while n % p == 0:
                n //= p
                e += 1
            counts[p] = counts.get(p, 0) + e
            if n == 1:
                return
    if n > 1 and gcd(n, _REST_PRODUCT) > 1:
        for p in _REST:
            if p * p > n:
                break
            if n % p == 0:
                e = 0
                while n % p == 0:
                    n //= p
                    e += 1
                counts[p] = counts.get(p, 0) + e
                if n == 1:
                    return
    if n > 1:
        _factor_hard(n, counts)


def sigma(n):
    counts = {}
    _factor_all(n, counts)
    result = 1
    for p, e in counts.items():
        result *= (pow(p, e + 1) - 1) // (p - 1)
    return result


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = os.listdir(in_dir)
    name = names[0]
    for cand in names:
        if cand.endswith(".in"):
            name = cand
            break
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    nums = list(map(int, data.split()))
    values = nums[1:1 + nums[0]] if nums else []
    cache = {}
    out = []
    for v in values:
        ans = cache.get(v)
        if ans is None:
            ans = sigma(v)
            cache[v] = ans
        out.append(str(ans))
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as fh:
        fh.write("\n".join(out))
        if out:
            fh.write("\n")


if __name__ == "__main__":
    main()
