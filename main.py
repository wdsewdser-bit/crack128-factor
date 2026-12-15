import os
from math import gcd, isqrt, prod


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


def rho(n, c=1):
    while True:
        y = 2
        r = 16
        g = 1
        while g == 1:
            x = y
            for _ in range(r >> 2):
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
            k = 0
            q = 1
            while k < r:
                ys = y
                for _ in range(min(128, r - k) >> 2):
                    y1 = (y * y + c) % n
                    y2 = (y1 * y1 + c) % n
                    y3 = (y2 * y2 + c) % n
                    y = (y3 * y3 + c) % n
                    q = q * (x - y1) * (x - y2) * (x - y3) * (x - y) % n
                g = gcd(q, n)
                if g != 1:
                    break
                k += 128
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if g != n:
            return g
        c += 1


def big(m, out, c=1):
    if is_prime(m):
        out.append(m)
        return
    r = isqrt(m)
    if r * r == m:
        big(r, out)
        big(r, out)
        return
    d = rho(m, c)
    big(d, out)
    big(m // d, out)


def prho(cs, outs):
    # Brent rho with y0=2, c=1 run on several numbers at once, packed
    # into one modulus; every number sees its own single-number sequence,
    # so split-off composite parts keep their place in the sequence.
    act = [(n, 2, outs[n]) for n in cs]
    r = 16
    while act:
        nxt = []
        npk = (len(act) + 4) // 5
        for j in range(npk):
            pk = act[j::npk]
            ns = []
            M = 1
            y = 0
            for n, v, o in pk:
                ns.append((n, o))
                if M == 1:
                    y = v
                else:
                    y += M * ((v - y) * pow(M, -1, n) % n)
                M *= n
            x = y
            for _ in range(r >> 2):
                y = (y * y + 1) % M
                y = (y * y + 1) % M
                y = (y * y + 1) % M
                y = (y * y + 1) % M
            k = 0
            q = 1
            while k < r:
                ys = y
                for _ in range(min(128, r - k) >> 2):
                    y1 = (y * y + 1) % M
                    y2 = (y1 * y1 + 1) % M
                    y3 = (y2 * y2 + 1) % M
                    y = (y3 * y3 + 1) % M
                    q = q * (x - y1) * (x - y2) * (x - y3) * (x - y) % M
                k += 128
                g = gcd(q, M)
                if g != 1:
                    keep = []
                    M = 1
                    for n, o in ns:
                        d = gcd(g, n)
                        if d == 1:
                            keep.append((n, o))
                            M *= n
                            continue
                        if d == n:
                            xs = x % n
                            z = ys % n
                            d = 1
                            while d == 1:
                                z = (z * z + 1) % n
                                d = gcd(xs - z, n)
                            if d == n:
                                big(n, o, 2)
                                continue
                        for e in (d, n // d):
                            if is_prime(e):
                                o.append(e)
                            elif M % e and gcd(e, M) == 1 and isqrt(e) ** 2 != e:
                                keep.append((e, o))
                                M *= e
                            else:
                                big(e, o)
                    if not keep:
                        break
                    ns = keep
                    x %= M
                    y %= M
                    q %= M
            else:
                for n, o in ns:
                    nxt.append((n, y % n, o))
        act = nxt
        r <<= 1


def solve(data):
    n = int(data[0])
    toks = data[1:n + 1]
    memo = {}
    comp = {}
    for t in toks:
        if t in memo:
            continue
        x = int(t)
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
            if is_prime(x):
                out.append(x)
            else:
                r = isqrt(x)
                if r * r == x:
                    big(r, out)
                    big(r, out)
                else:
                    comp[x] = None
                    out.append(-x)
        memo[t] = out
    if comp:
        cl = []
        P = prod(comp) if len(comp) > 1 else 0
        for m in comp:
            o = comp[m] = []
            g = gcd(m, P // m) if P else 1
            if g == 1:
                cl.append(m)
            elif g == m:
                big(m, o)
            else:
                big(g, o)
                big(m // g, o)
        prho(cl, comp)
    res = []
    for t in toks:
        s = memo[t]
        if type(s) is list:
            if s and s[-1] < 0:
                s = s[:-1] + comp[-s[-1]]
                s.sort()
            s = memo[t] = ' '.join(map(str, s))
        res.append(s)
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
