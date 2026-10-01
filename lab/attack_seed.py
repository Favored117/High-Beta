import time, random
from csprng import HmacDrbg

def weak_generator(created_at: int) -> HmacDrbg:
    return HmacDrbg(created_at.to_bytes(8, "big"))   # the flaw: timestamp seed

now = int(time.time())
created = now - random.randrange(86400)
victim = weak_generator(created)

observed    = [victim.rand_digit() for _ in range(8)]   # attacker sees these
actual_next = [victim.rand_digit() for _ in range(5)]   # attacker wants these

for guess in range(now - 86400, now + 1):
    g = weak_generator(guess)
    if [g.rand_digit() for _ in range(8)] == observed:
        predicted = [g.rand_digit() for _ in range(5)]
        print("seed found:", guess, "(true:", created, ")")
        print("predicted:", predicted)
        print("actual:   ", actual_next)
        break
