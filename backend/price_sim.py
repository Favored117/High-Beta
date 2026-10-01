"""Market-like tick generator driven by the HMAC_DRBG CSPRNG.

price(t+1) = price(t) * exp(sigma*Z - sigma^2/2)   (geometric random walk)
Z ~ N(0,1) via Box-Muller from CSPRNG uniforms.
beta scales volatility: beta=1 is the base, higher = wilder moves.
"""
import math
from csprng import HmacDrbg, secure_generator

class PriceSim:
    def __init__(self, start=6219.7920, base_sigma=0.0001, beta=1.0,
                 decimals=4, drbg: HmacDrbg = None):
        self.price = start
        self.sigma = base_sigma * beta
        self.decimals = decimals
        self.rng = drbg or secure_generator()

    def _uniform(self) -> float:
        n = int.from_bytes(self.rng.generate(7), "big") >> 3   # 53 bits
        return (n + 0.5) / (1 << 53)                           # in (0,1)

    def _normal(self) -> float:
        u1, u2 = self._uniform(), self._uniform()
        return math.sqrt(-2.0 * math.log(u1)) * math.cos(2.0 * math.pi * u2)

    def next_tick(self) -> float:
        z = self._normal()
        self.price *= math.exp(self.sigma * z - 0.5 * self.sigma ** 2)
        self.price = round(self.price, self.decimals)
        return self.price

    def last_digit(self) -> int:
        return int(round(self.price * 10 ** self.decimals)) % 10

def is_match(price: float, target: int, decimals=4) -> bool:
    return int(round(price * 10 ** decimals)) % 10 == target

def is_differ(price: float, target: int, decimals=4) -> bool:
    return not is_match(price, target, decimals)
