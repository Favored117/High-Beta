import hmac, hashlib, os

class HmacDrbg:
    def __init__(self, seed: bytes):
        self.K = b"\x00" * 32
        self.V = b"\x01" * 32
        self._update(seed)

    def _hmac(self, key, data):
        return hmac.new(key, data, hashlib.sha256).digest()

    def _update(self, data=b""):
        self.K = self._hmac(self.K, self.V + b"\x00" + data)
        self.V = self._hmac(self.K, self.V)
        if data:
            self.K = self._hmac(self.K, self.V + b"\x01" + data)
            self.V = self._hmac(self.K, self.V)

    def generate(self, n: int) -> bytes:
        out = b""
        while len(out) < n:
            self.V = self._hmac(self.K, self.V)
            out += self.V
        self._update()
        return out[:n]

    def rand_digit(self) -> int:
        # rejection sampling avoids modulo bias (250 is divisible by 10)
        while True:
            b = self.generate(1)[0]
            if b < 250:
                return b % 10

def secure_generator() -> HmacDrbg:
    return HmacDrbg(os.urandom(48))   # 384 bits of OS entropy
