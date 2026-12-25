"""Small vector maths: V, Quaternion, Euler, Matrix, noise. World: metres, Z up, right-handed. Run this file to test it."""
import math, random
import numpy as np

class V:
    __slots__ = ('x', 'y', 'z')
    def __init__(s, t=(0, 0, 0)): s.x, s.y, s.z = (float(a) for a in t)
    def __iter__(s): return iter((s.x, s.y, s.z))
    def __len__(s): return 3
    def __getitem__(s, i): return (s.x, s.y, s.z)[i]
    def __setitem__(s, i, v): setattr(s, 'xyz'[i], float(v))
    def __repr__(s): return f'V(({s.x:.4f}, {s.y:.4f}, {s.z:.4f}))'
    def __add__(s, o): x, y, z = o; return V((s.x + x, s.y + y, s.z + z))
    __radd__ = __add__
    def __sub__(s, o): x, y, z = o; return V((s.x - x, s.y - y, s.z - z))
    def __rsub__(s, o): return V(o) - s
    def __mul__(s, k): return V((s.x * k, s.y * k, s.z * k))
    __rmul__ = __mul__
    def __truediv__(s, k): return s * (1 / k)
    def __neg__(s): return V((-s.x, -s.y, -s.z))
    @property
    def length(s): return math.sqrt(s.x * s.x + s.y * s.y + s.z * s.z)
    def normalized(s): l = s.length; return s * (1 / l) if l > 1e-12 else V()
    def dot(s, o): return s.x * o[0] + s.y * o[1] + s.z * o[2]
    def cross(s, o): x, y, z = o; return V((s.y * z - s.z * y, s.z * x - s.x * z, s.x * y - s.y * x))
    def lerp(s, o, u): return s + (V(o) - s) * u
    def angle(s, o): return math.acos(max(-1, min(1, s.normalized().dot(V(o).normalized()))))
    def copy(s): return V(s)
    def to_track_quat(s, track='-Z', up='Y'):
        """Rotation that points the local Z (or -Z) axis along this vector, with local Y as far up as it goes."""
        z = s.normalized() * (-1 if track == '-Z' else 1); y = V((0, 0, 1)) - z * z.z
        if y.length < 1e-5: y = V((0, 1, 0))
        y = y.normalized(); return Matrix((y.cross(z), y, z)).transposed().to_quaternion()

class Quaternion:
    __slots__ = ('w', 'x', 'y', 'z')
    def __init__(s, a=(1, 0, 0, 0), angle=None):
        if angle is not None: a = V(a).normalized() * math.sin(angle / 2); a = (math.cos(angle / 2), *a)
        s.w, s.x, s.y, s.z = (float(v) for v in a)
    def __iter__(s): return iter((s.w, s.x, s.y, s.z))
    def __len__(s): return 4
    def __matmul__(s, o):
        w, x, y, z = s.w, s.x, s.y, s.z
        if isinstance(o, Quaternion): a, b, c, d = o.w, o.x, o.y, o.z; return Quaternion((w * a - x * b - y * c - z * d, w * b + x * a + y * d - z * c, w * c - x * d + y * a + z * b, w * d + x * c - y * b + z * a))
        a, b, c = o; tx, ty, tz = 2 * (y * c - z * b), 2 * (z * a - x * c), 2 * (x * b - y * a); return V((a + w * tx + y * tz - z * ty, b + w * ty + z * tx - x * tz, c + w * tz + x * ty - y * tx))
    def __neg__(s): return Quaternion([-a for a in s])
    def dot(s, o): return sum(a * b for a, b in zip(s, o))
    def normalized(s): l = math.sqrt(s.dot(s)) or 1; return Quaternion([a / l for a in s])
    def inverted(s): n = s.dot(s); return Quaternion((s.w / n, -s.x / n, -s.y / n, -s.z / n))
    def slerp(s, o, u):
        d = s.dot(o); o = -o if d < 0 else o; d = min(1, abs(d)); a = math.acos(d)
        if a < 1e-5: return Quaternion([p + (q - p) * u for p, q in zip(s, o)]).normalized()
        i, j = math.sin((1 - u) * a) / math.sin(a), math.sin(u * a) / math.sin(a); return Quaternion([p * i + q * j for p, q in zip(s, o)])
    def to_matrix(s): return Matrix([s @ V(e) for e in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]).transposed()
    def to_euler(s): return s.to_matrix().to_euler()
    def to_quaternion(s): return s.copy()
    def copy(s): return Quaternion(s)
    def __repr__(s): return f'Quaternion({tuple(round(a, 4) for a in s)})'

class Euler(V):
    """Angles in radians, turned round X, then Y, then Z."""
    __slots__ = ()
    def to_quaternion(s):
        a, b, c = s.x / 2, s.y / 2, s.z / 2; ca, sa, cb, sb, cc, sc_ = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
        return Quaternion((ca * cb * cc + sa * sb * sc_, sa * cb * cc - ca * sb * sc_, ca * sb * cc + sa * cb * sc_, ca * cb * sc_ - sa * sb * cc))
    def to_matrix(s): return s.to_quaternion().to_matrix()
    def copy(s): return Euler(s)

class Matrix:
    """3x3 or 4x4, rows first."""
    __slots__ = ('m',)
    def __init__(s, rows=None): s.m = np.eye(4) if rows is None else np.array([list(r) for r in rows], float)
    @staticmethod
    def Rotation(a, n, axis): return (lambda q: q.to_matrix() if n == 3 else q.to_matrix().to_4x4())(Quaternion({'X': (1, 0, 0), 'Y': (0, 1, 0), 'Z': (0, 0, 1)}[axis] if isinstance(axis, str) else axis, a))
    @staticmethod
    def Translation(v): r = Matrix(); r.m[:3, 3] = list(v); return r
    @staticmethod
    def Diagonal(d): return Matrix(np.diag(list(d)))
    @staticmethod
    def TRS(loc, q, scale=(1, 1, 1)): r = Matrix(); r.m[:3, :3] = q.to_matrix().m * np.array(list(scale)); r.m[:3, 3] = list(loc); return r
    def __matmul__(s, o):
        if isinstance(o, Matrix): return Matrix(s.m @ o.m)
        m = s.m; x, y, z = o; r = [m[i, 0] * x + m[i, 1] * y + m[i, 2] * z + (m[i, 3] if len(m) == 4 else 0) for i in range(3)]; return V(r)
    def __getitem__(s, i): return s.m[i]
    def inverted(s): return Matrix(np.linalg.inv(s.m))
    def transposed(s): return Matrix(s.m.T)
    def copy(s): return Matrix(s.m)
    def to_3x3(s): return Matrix(s.m[:3, :3])
    def to_4x4(s): r = Matrix(); r.m[:3, :3] = s.m[:3, :3]; return r
    @property
    def translation(s): return V(s.m[:3, 3])
    def to_translation(s): return s.translation
    def to_scale(s): return V(np.linalg.norm(s.m[:3, :3], axis=0))
    def _r(s): a = s.m[:3, :3]; a = a / np.linalg.norm(a, axis=0); return -a if np.linalg.det(a) < 0 else a
    def to_quaternion(s):
        a = s._r(); t = a[0, 0] + a[1, 1] + a[2, 2]
        if t > 0: k = math.sqrt(t + 1) * 2; return Quaternion((k / 4, (a[2, 1] - a[1, 2]) / k, (a[0, 2] - a[2, 0]) / k, (a[1, 0] - a[0, 1]) / k))
        i = int(np.argmax(np.diag(a))); j, l = (i + 1) % 3, (i + 2) % 3; k = math.sqrt(1 + a[i, i] - a[j, j] - a[l, l]) * 2; q = [0, 0, 0, 0]
        q[0] = (a[l, j] - a[j, l]) / k; q[i + 1] = k / 4; q[j + 1] = (a[j, i] + a[i, j]) / k; q[l + 1] = (a[l, i] + a[i, l]) / k; return Quaternion(q)
    def to_euler(s): a = s._r(); c = math.hypot(a[0, 0], a[1, 0]); return Euler((math.atan2(a[2, 1], a[2, 2]), math.atan2(-a[2, 0], c), math.atan2(a[1, 0], a[0, 0])) if c > 1e-6 else (math.atan2(-a[1, 2], a[1, 1]), math.atan2(-a[2, 0], c), 0))

class noise:
    _p = random.Random(7).sample(range(256), 256) * 2
    @staticmethod
    def noise(v):
        """Smooth noise, about -1 to 1, the same for the same point."""
        P = noise._p; x, y, z = v; X, Y, Z = math.floor(x), math.floor(y), math.floor(z); x, y, z = x - X, y - Y, z - Z; f = lambda t: t * t * t * (t * (t * 6 - 15) + 10); u, w, s = f(x), f(y), f(z); L = lambda t, a, b: a + t * (b - a)
        def g(i, j, k):
            h = P[P[P[(X + i) & 255] + ((Y + j) & 255)] + ((Z + k) & 255)] & 15; a, b, c = x - i, y - j, z - k; p = a if h < 8 else b; q = b if h < 4 else a if h in (12, 14) else c; return (p if not h & 1 else -p) + (q if not h & 2 else -q)
        return L(s, L(w, L(u, g(0, 0, 0), g(1, 0, 0)), L(u, g(0, 1, 0), g(1, 1, 0))), L(w, L(u, g(0, 0, 1), g(1, 0, 1)), L(u, g(0, 1, 1), g(1, 1, 1))))

if __name__ == '__main__':
    near = lambda a, b: all(abs(x - y) < 1e-6 for x, y in zip(a, b)); r = random.Random(1)
    for _ in range(200):
        e = Euler([r.uniform(-1.5, 1.5) for _ in 'xyz']); v = V([r.uniform(-2, 2) for _ in 'xyz']); q = e.to_quaternion(); m = Matrix.Rotation(e.z, 3, 'Z') @ Matrix.Rotation(e.y, 3, 'Y') @ Matrix.Rotation(e.x, 3, 'X')
        assert near(q @ v, m @ v) and near(m.to_quaternion() @ v, m @ v) and near(m.to_euler(), e) and near(q.inverted() @ (q @ v), v)
        assert near(v.to_track_quat('-Z', 'Y') @ V((0, 0, -1)), v.normalized()) and near(v.to_track_quat('Z', 'Y') @ V((0, 0, 1)), v.normalized()) and (v.to_track_quat() @ V((0, 1, 0))).z >= 0
        t = Matrix.TRS(v, q, (2, 3, 4)); assert near(t @ V((1, 1, 1)), v + q @ V((2, 3, 4))) and near(t.inverted() @ (t @ v), v) and near(t.to_quaternion() @ v, q @ v)
    print('vec ok')
