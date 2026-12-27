"""Public arithmetic and flag serialization for Palimpsest: The Jet Switch."""

from dataclasses import dataclass
import hashlib
import hmac
import struct

P = 2147483647
DEGREE = 25
LINES = 7
POINTS = LINES*(LINES-1)//2


@dataclass(frozen=True, slots=True)
class K:
    """a + b*i in F_p[i], where i*i = -1."""
    a: int = 0
    b: int = 0

    def __post_init__(self):
        object.__setattr__(self, 'a', self.a % P)
        object.__setattr__(self, 'b', self.b % P)

    @staticmethod
    def coerce(value):
        return value if isinstance(value, K) else K(value)

    def __bool__(self):
        return bool(self.a or self.b)

    def __add__(self, other):
        other = self.coerce(other)
        return K(self.a+other.a, self.b+other.b)

    __radd__ = __add__

    def __neg__(self):
        return K(-self.a, -self.b)

    def __sub__(self, other):
        other = self.coerce(other)
        return K(self.a-other.a, self.b-other.b)

    def __rsub__(self, other):
        return self.coerce(other)-self

    def __mul__(self, other):
        other = self.coerce(other)
        return K(self.a*other.a-self.b*other.b, self.a*other.b+self.b*other.a)

    __rmul__ = __mul__

    def conjugate(self):
        return K(self.a, -self.b)

    def inverse(self):
        norm_inverse = pow((self.a*self.a+self.b*self.b) % P, -1, P)
        return K(self.a*norm_inverse, -self.b*norm_inverse)

    def __truediv__(self, other):
        return self*self.coerce(other).inverse()

    def __rtruediv__(self, other):
        return self.coerce(other)*self.inverse()

    def __pow__(self, power):
        if power < 0:
            return self.inverse()**(-power)
        result = K(1)
        base = self
        while power:
            if power & 1:
                result *= base
            base *= base
            power >>= 1
        return result

    def pair(self):
        return self.a, self.b


def key_for(records):
    """records: (x,y,curvature_B_in_A-curvature_A) for all 15 intersections."""
    ordered = sorted(records, key=lambda row: (row[0].pair(), row[1].pair()))
    raw = b''.join(struct.pack('>II', *value.pair()) for row in ordered for value in row)
    return hashlib.sha256(b'jet-switch/v1/key/' + raw).digest()


def seal(flag, records):
    key = key_for(records)
    pad = hashlib.shake_256(b'jet-switch/v1/pad/' + key).digest(len(flag))
    ciphertext = bytes(a ^ b for a, b in zip(flag, pad))
    mac = hmac.digest(key, b'jet-switch/v1/mac/' + ciphertext, 'sha256')
    return {'ciphertext': ciphertext.hex(), 'mac': mac.hex()}
