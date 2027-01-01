"""Print exact PARI a_p in order for a bounded interval of primes.

Used in a separate process when the 32-bit counter cannot handle the interval
and smalljac is unavailable or fails. No cypari2 object crosses a thread.
"""
import sys

from cypari2 import Pari


def main():
    if len(sys.argv) != 4:
        raise SystemExit("usage: pari_chunk.py a1,a2,a3,a4,a6 lo hi")
    coeffs = list(map(int, sys.argv[1].split(",")))
    lo, hi = map(int, sys.argv[2:])
    if len(coeffs) != 5 or not 2 <= lo <= hi <= 8_000_000_000:
        raise SystemExit("invalid interval or model")
    pari = Pari(64_000_000, 1_000_000_000)
    E = pari.ellinit(coeffs)
    count = pari("(E,a,b)->my(v=vectorsmall(primepi(b)-primepi(a-1)),i=0); "
                 "forprime(p=a,b,v[i++]=ellap(E,p)); v")
    for a in range(lo, hi + 1, 200_000):
        values = count(E, a, min(a + 199_999, hi))
        sys.stdout.write(" ".join(str(int(v)) for v in values) + "\n")


if __name__ == "__main__":
    main()
