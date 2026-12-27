import hashlib
import hmac
import json
import os
import secrets

TAG_FIELD = 2147483647
FIELDS = (2305843009213693951, 2305843009213693921, 2305843009213693907)
SHARED = 64
LOCAL = 8
RECEIPTS = 26
rng = secrets.SystemRandom()


def token():
    return rng.randrange(TAG_FIELD)


def projective(points):
    while True:
        a, b, c, d = [token() for _ in range(4)]
        if (a * d - b * c) % TAG_FIELD and all(
            (c * x + d) % TAG_FIELD for x in points
        ):
            return {
                x: (a * x + b) * pow((c * x + d) % TAG_FIELD, -1, TAG_FIELD)
                % TAG_FIELD
                for x in points
            }


def interpret(word, index):
    if index == 0:
        return int.from_bytes(word, "little")
    if index == 1:
        return int.from_bytes(word, "big")
    return word[0] + 256 * (255 - word[1])


def digest(ledger):
    return hashlib.sha256(
        b"SALT-LAKE/QUARANTINE\x00" + b"".join(ledger)
    ).digest()


def seal(flag, key):
    nonce = secrets.token_bytes(16)
    stream = hashlib.shake_256(b"dispatch\x00" + key + nonce).digest(len(flag))
    encrypted = bytes(a ^ b for a, b in zip(flag, stream))
    tag = hmac.digest(key, b"receipt\x00" + encrypted + nonce, "sha256")
    return {"nonce": nonce.hex(), "dispatch": encrypted.hex(), "seal": tag.hex()}


def generate(flag):
    labels = rng.sample(range(TAG_FIELD), SHARED + len(FIELDS) * LOCAL)
    core = labels[:SHARED]
    values = {x: secrets.token_bytes(2) for x in labels}
    decoders = []
    for i, q in enumerate(FIELDS):
        tickets = core + labels[SHARED + i * LOCAL:SHARED + (i + 1) * LOCAL]
        aliases = projective(tickets)
        rng.shuffle(tickets)
        balances = [
            interpret(values[x], i)
            for x in tickets
        ]
        receipts = []
        for _ in range(RECEIPTS):
            coefficients = [rng.randrange(q) for _ in tickets]
            salt = rng.randrange(q)
            cut = rng.randrange(16, 21)
            reading = (salt + sum(a * b for a, b in zip(coefficients, balances))) % q
            receipts.append([cut, salt, coefficients, reading >> cut])
        decoders.append({
            "field": q,
            "tickets": [aliases[x] for x in tickets],
            "receipts": receipts,
        })
        if i == 0:
            original_order = sorted(core, key=aliases.__getitem__)
    key = digest([values[x] for x in original_order])
    return {"dispatchers": decoders, "transmission": seal(flag, key)}


if __name__ == "__main__":
    print(json.dumps(generate(os.environ["FLAG"].encode()), separators=(",", ":")))

