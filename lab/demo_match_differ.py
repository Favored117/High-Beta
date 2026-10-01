from collections import Counter
from price_sim import PriceSim, is_match, is_differ

TARGET = 2          # the "matching digit" you pick
TICKS  = 200_000

sim = PriceSim(start=6219.7920, base_sigma=0.0001, beta=1.0)

print("first 10 ticks:")
for _ in range(10):
    p = sim.next_tick()
    print(f"  {p:,.4f}  last digit={sim.last_digit()}  match={is_match(p, TARGET)}")

digits, matches = Counter(), 0
after_match, after_match_hits = 0, 0
prev_matched = False
for _ in range(TICKS):
    p = sim.next_tick()
    digits[sim.last_digit()] += 1
    m = is_match(p, TARGET)
    if prev_matched:
        after_match += 1
        after_match_hits += m
    matches += m
    prev_matched = m

print("\ndigit frequencies:", {d: round(digits[d]/TICKS, 4) for d in range(10)})
print(f"P(match {TARGET})                = {matches/TICKS:.4f}   (expected 0.1000)")
print(f"P(differ)                  = {1-matches/TICKS:.4f}   (expected 0.9000)")
print(f"P(match | previous matched) = {after_match_hits/after_match:.4f}   (expected 0.1000)")
