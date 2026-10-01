from csprng import secure_generator

g = secure_generator()
hits, trials = 0, 200_000
prev = g.rand_digit()
for _ in range(trials):
    nxt = g.rand_digit()
    if nxt == prev:          # naive "predict same as last digit" strategy
        hits += 1
    prev = nxt
print(f"hit rate: {hits/trials:.4f}  (chance = 0.1000)")
