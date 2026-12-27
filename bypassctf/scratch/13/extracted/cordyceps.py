import hashlib
import hmac
import json
import os
import secrets
from pathlib import Path

Q = (8191, 8209, 8219, 8221, 8231, 8233, 8237, 8243, 8263, 8269, 8273, 8287)
M = 144
N = 38
C = 6
K = 13
rng = secrets.SystemRandom()


def random_matrix(rows, cols, modulus):
    return [[rng.randrange(modulus) for _ in range(cols)] for _ in range(rows)]


def profile():
    z = [rng.randrange(-2, 3) for _ in range(6)]
    return z + [z[i] * z[(i + 1) % 6] for i in range(6)] + [z[0] * z[2] * z[4]]


def encode_key(matrices, strains):
    packed = json.dumps([matrices, sorted(strains)], separators=(",", ":")).encode()
    return hashlib.sha256(b"CORDYCEPS/2\x00" + packed).digest()


def canonical_strain(values):
    sign = next((1 if v > 0 else -1 for v in values if v), 1)
    return [sign * v for v in values]


def seal(flag, key):
    nonce = secrets.token_bytes(16)
    stream = hashlib.shake_256(b"radio\x00" + key + nonce).digest(len(flag))
    ciphertext = bytes(a ^ b for a, b in zip(flag, stream))
    tag = hmac.digest(key, b"verify\x00" + nonce + ciphertext, "sha256")
    return [nonce.hex(), ciphertext.hex(), tag.hex()]


def generate(flag):
    H = [profile() for _ in range(M)]
    order = list(range(M))
    rng.shuffle(order)
    captures = []
    matrices = []
    for i, q in enumerate(Q):
        omitted = set(order[i * (M // len(Q)):(i + 1) * (M // len(Q))])
        S = random_matrix(N, C, q)
        E = random_matrix(K, C, q)
        matrices.append(S)
        rows = []
        for t in range(M):
            if t in omitted:
                continue
            a = random_matrix(1, N, q)[0]
            g = rng.randrange(1, q)
            b = [
                (
                    sum(x * s[j] for x, s in zip(a, S))
                    + g * sum(x * e[j] for x, e in zip(H[t], E))
                ) % q
                for j in range(C)
            ]
            rows.append([t, g, a, b])
        rng.shuffle(rows)
        captures.append([q, rows])
    return {"captures": captures, "transmission": seal(flag, encode_key(matrices, [canonical_strain([row[j] for row in H]) for j in range(6)]))}


if __name__ == "__main__":
    flag = os.environ["FLAG"].encode()
    print(json.dumps(generate(flag), separators=(",", ":")))


