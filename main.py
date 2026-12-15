import os
from math import gcd, isqrt


def _primes(n):
    s = bytearray([1]) * n
    s[0] = s[1] = 0
    for i in range(2, isqrt(n) + 1):
        if s[i]:
            s[i * i::i] = bytes(len(range(i * i, n, i)))
    return [i for i in range(n) if s[i]]


SP = _primes(1000)
P1 = 1
for _p in SP:
    P1 *= _p
B2 = 1000 * 1000


def is_prime(n):
    # n odd, no prime factor below 1000
    if n < B2:
        return True
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    if n < 4759123141:
        bases = (2, 7, 61)
    elif n < 1122004669633:
        bases = (2, 13, 23, 1662803)
    elif n < 341550071728321:
        bases = (2, 3, 5, 7, 11, 13, 17)
    else:
        bases = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
    m = n - 1
    for a in bases:
        x = pow(a, d, n)
        if x == 1 or x == m:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == m:
                break
        else:
            return False
    return True


def rho(n):
    c = 1
    while True:
        y = 2
        x = y
        q = 1
        g = 1
        r = 1
        m = 128
        ys = y
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(m, r - k)):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += m
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if g != n:
            return g
        c += 1


def big(m, out):
    if is_prime(m):
        out.append(m)
        return
    r = isqrt(m)
    if r * r == m:
        big(r, out)
        big(r, out)
        return
    d = rho(m)
    big(d, out)
    big(m // d, out)


def factor(x):
    out = []
    g = gcd(x, P1)
    if g > 1:
        for p in SP:
            if g % p == 0:
                x //= p
                out.append(p)
                while x % p == 0:
                    x //= p
                    out.append(p)
                g //= p
                if g == 1:
                    break
    if x > 1:
        big(x, out)
        out.sort()
    return out


def solve(data):
    n = int(data[0])
    res = []
    for t in data[1:n + 1]:
        res.append(' '.join(map(str, factor(int(t)))))
    return '\n'.join(res) + '\n'


def main():
    ind = os.environ.get('MAKEFUN_INPUT_DIR') or '/input'
    outd = os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
    if not os.path.isdir(ind):
        import sys
        sys.stdout.write(solve(sys.stdin.read().split()))
        return
    for f in os.listdir(ind):
        if f.endswith('.in'):
            with open(os.path.join(ind, f), 'rb') as fh:
                data = fh.read().split()
            with open(os.path.join(outd, f[:-3] + '.out'), 'w') as fh:
                fh.write(solve(data))


if __name__ == '__main__':
    main()
