import itertools
import math

from jet_spec import K, P, DEGREE, LINES, POINTS, seal

ZERO, ONE = K(0), K(1)

def transpose(matrix):
    return [list(col) for col in zip(*matrix)]


def mv(matrix, vector):
    return [sum((a*b for a, b in zip(row, vector)), ZERO) for row in matrix]


def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def normalize(vector):
    scale = next(a for a in vector if a).inverse()
    return tuple(a*scale for a in vector)


def intersect(a, b):
    x, y, z = cross(a, b)
    return x/z, y/z


def line_through(a, b):
    return normalize(cross((*a, ONE), (*b, ONE)))


def series_product(a, b):
    return (a[0]*b[0], a[0]*b[1]+a[1]*b[0], a[0]*b[2]+a[1]*b[1]+a[2]*b[0])


def series_divide(n, d):
    a = n[0]/d[0]
    b = (n[1]-a*d[1])/d[0]
    c = (n[2]-a*d[2]-b*d[1])/d[0]
    return a, b, c


def transform_jet(jet, matrix):
    x, y, slope, curve = jet
    vectors = ((x, y, ONE), (ONE, slope, ZERO), (ZERO, curve, ZERO))
    u, v, w = transpose([mv(matrix, direction) for direction in vectors])
    x0, x1, x2 = series_divide(u, w)
    y0, y1, y2 = series_divide(v, w)
    new_slope = y1/x1
    new_curve = (y2-new_slope*x2)/(x1*x1)
    return x0, y0, new_slope, new_curve


def transform_quadratic_jet(jet, matrix):
    x, y, slope, curve = jet
    u = (x, ONE, ZERO)
    v = (y, slope, curve)
    terms = (series_product(u, u), series_product(u, v), series_product(v, v),
             u, v, (ONE, ZERO, ZERO))
    numerator_x, numerator_y, denominator = [
        tuple(sum((a*term[d] for a, term in zip(row, terms)), ZERO) for d in range(3))
        for row in matrix
    ]
    x0, x1, x2 = series_divide(numerator_x, denominator)
    y0, y1, y2 = series_divide(numerator_y, denominator)
    new_slope = y1/x1
    return x0, y0, new_slope, (y2-new_slope*x2)/(x1*x1)


def determinant(matrix):
    return sum(a*b for a,b in zip(matrix[0], cross(matrix[1], matrix[2])))


def random_k(rng, rational=False):
    return K(rng.randrange(P), 0 if rational else rng.randrange(P))


def geometry(rng):
    while True:
        lines = []
        for _ in range(LINES//2):
            line = (ONE, random_k(rng), random_k(rng))
            lines.extend((line, tuple(x.conjugate() for x in line)))
        lines.append((ONE, random_k(rng, True), random_k(rng, True)))
        if len(set(lines)) != LINES:
            continue
        try:
            points = [intersect(a, b) for a, b in itertools.combinations(lines, 2)]
        except ValueError:
            continue
        if len(set(points)) != POINTS or len({x for x, _ in points}) != POINTS:
            continue
        by_line = {}
        for a, b in itertools.combinations(points, 2):
            by_line.setdefault(line_through(a, b), set()).update((a, b))
        recovered = {line for line, pts in by_line.items() if len(pts) >= LINES-1}
        if recovered == {normalize(line) for line in lines}:
            return points


def make_jets(points, rng):
    a, b = {}, {}
    for point in points:
        if point in a:
            continue
        partner = tuple(x.conjugate() for x in point)
        fixed = partner == point
        slope = random_k(rng, fixed)
        curve_a, curve_b = random_k(rng, fixed), random_k(rng, fixed)
        a[point] = (*point, slope, curve_a)
        b[point] = (*point, slope, curve_b)
        a[partner] = tuple(x.conjugate() for x in a[point])
        b[partner] = tuple(x.conjugate() for x in b[point])
    return a, b


def change_chart(jets, rng):
    cremona = [[ZERO, ZERO, ZERO, ZERO, ONE, ZERO],
               [ZERO, ZERO, ZERO, ONE, ZERO, ZERO],
               [ZERO, ONE, ZERO, ZERO, ZERO, ZERO]]
    while True:
        left = [[random_k(rng, True) for _ in range(3)] for _ in range(3)]
        right = [[random_k(rng, True) for _ in range(3)] for _ in range(3)]
        try:
            if not determinant(left) or not determinant(right):
                continue
            switched = [transform_jet(transform_quadratic_jet(transform_jet(jet, right), cremona), left)
                        for jet in jets]
        except ValueError:
            continue
        if len({jet[0] for jet in switched}) == POINTS:
            return switched


def random_weights(jets, rng):
    by_point = {}
    for jet in jets:
        point = jet[:2]
        if point in by_point:
            continue
        partner = tuple(x.conjugate() for x in point)
        fixed = partner == point
        top = ZERO
        while not top:
            top = random_k(rng, fixed)
        weights = (random_k(rng, fixed), random_k(rng, fixed), top)
        by_point[point] = weights
        by_point[partner] = tuple(w.conjugate() for w in weights)
    return by_point


def powers(series):
    result = [(ONE, ZERO, ZERO)]
    for _ in range(DEGREE):
        result.append(series_product(result[-1], series))
    return result


def encode(jets, rng):
    weights = random_weights(jets, rng)
    coordinates = [(a, b) for a in range(DEGREE+1) for b in range(DEGREE+1-a)]
    moments = {ab: ZERO for ab in coordinates}
    for x, y, slope, curve in jets:
        x_powers = powers((x, ONE, ZERO))
        y_powers = powers((y, slope, curve))
        for a, b in coordinates:
            value = series_product(x_powers[a], y_powers[b])
            moments[a, b] += sum((w*s for w, s in zip(weights[x, y], value)), ZERO)
    coefficients = []
    for a, b in coordinates:
        if moments[a, b].b:
            raise ValueError('archive failed Galois descent')
        coefficient = math.comb(DEGREE, a)*math.comb(DEGREE-a, b)*moments[a, b].a % P
        coefficients.append([a, b, coefficient])
    rng.shuffle(coefficients)
    return coefficients


def generate(flag, rng):
    points = geometry(rng)
    a, b = make_jets(points, rng)
    records = [(x, y, b[x, y][3]-a[x, y][3]) for x, y in points]
    return {'format': 'jet-switch-1',
            'vellum': encode(list(a.values()), rng),
            'glass': encode(change_chart(list(b.values()), rng), rng),
            'seal': seal(flag, records)}
