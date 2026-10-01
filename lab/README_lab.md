# rng_lab

Build a CSPRNG (HMAC_DRBG), then attack weak versions of it.

Run in order (Python 3.9+, no installs):

    python attack_seed.py     # weak timestamp seed -> broken in seconds
    python attack_state.py    # leaked state -> future predictable
    python attack_secure.py   # properly seeded -> no better than chance (~10%)

Files: csprng.py is the generator; the attack_* scripts import it.
Educational only. For real use, rely on `secrets` / `os.urandom`.
