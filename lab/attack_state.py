from csprng import secure_generator, HmacDrbg

victim = secure_generator()
victim.generate(100)                       # some history

# Suppose a bug (memory dump, log line, debug endpoint) leaks the state
K, V = victim.K, victim.V

clone = HmacDrbg(b"")
clone.K, clone.V = K, V

print("victim :", victim.generate(8).hex())
print("clone  :", clone.generate(8).hex())   # identical: future is predictable
