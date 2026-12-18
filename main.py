# sigma(x), x < 2**62: strip small primes, Sinclair
# Miller-Rabin, Pollard-Brent for what is left.
import os, sys
from math import gcd, isqrt
SMALL = [p for p in range(2, 100) if all(p % q for q in range(2, p))]
BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
def prime(n):
  if n < 2: return False
  for p in SMALL:
    if n % p == 0: return n == p
  d = n - 1
  s = (d & -d).bit_length() - 1
  d >>= s
  for a in BASES:
    a %= n
    if a < 2: continue
    x = pow(a, d, n)
    if x in (1, n - 1): continue
    for _ in range(s - 1):
      x = x * x % n
      if x == n - 1: break
    else: return False
  return True
def factor(n):
  # Brent rho, gcd batched 128-wide; replay an overshot
  # batch singly, then retry with the next constant.
  c = 1
  while True:
    y = x = ys = 2
    r = g = 1
    while g == 1:
      x = y
      for _ in range(r): y = (y * y + c) % n
      k = 0
      while k < r and g == 1:
        ys, q = y, 1
        for _ in range(min(128, r - k)):
          y = (y * y + c) % n
          q = q * (x - y) % n
        g, k = gcd(q, n), k + 128
      r *= 2
    if g == n:
      g = 1
      while g == 1:
        ys = (ys * ys + c) % n
        g = gcd(x - ys, n)
    if g < n: return g
    c += 1
def collect(n, bag):
  if n == 1: return
  root = isqrt(n)
  if root * root == n:
    collect(root, bag); collect(root, bag)
  elif prime(n): bag.append(n)
  else:
    d = factor(n)
    collect(d, bag); collect(n // d, bag)
cache = {}
def sigma(n):
  if n in cache: return cache[n]
  rest, powers = n, {}
  for p in SMALL:
    while rest % p == 0:
      rest //= p; powers[p] = powers.get(p, 0) + 1
    if rest == 1: break
  if rest > 1:
    bag = []; collect(rest, bag)
    for p in bag: powers[p] = powers.get(p, 0) + 1
  total = 1
  for p, e in powers.items(): total *= (p ** (e + 1) - 1) // (p - 1)
  cache[n] = total
  return total
def solve(data):
  nums = list(map(int, data.split()))
  if not nums: return b""
  return "".join(f"{sigma(x)}\n" for x in nums[1:1 + nums[0]]).encode()
def main():
  in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
  out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
  try:
    names = [n for n in os.listdir(in_dir) if n.endswith(".in")]
  except OSError:
    names = []
  if not names:
    sys.stdout.buffer.write(solve(sys.stdin.buffer.read())); return
  with open(in_dir + "/" + names[0], "rb") as fh: data = fh.read()
  with open(out_dir + "/" + names[0][:-3] + ".out", "wb") as fh:
    fh.write(solve(data))
if __name__ == "__main__": main()
