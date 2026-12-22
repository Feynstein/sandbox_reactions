import json, struct, numpy as np
CH = 14
def read(path):
    raw = open(path, "rb").read()
    n = struct.unpack("<I", raw[8:12])[0]
    head = json.loads(raw[12:12 + n])
    w, h = head["width"], head["height"]
    a = np.frombuffer(raw[12 + n:], dtype="<f4").copy()
    return head, a.reshape(-1, h, w)
def write(path, head, planes):
    hb = json.dumps(head).encode()
    open(path, "wb").write(b"SRDUMP01" + struct.pack("<I", len(hb)) + hb + planes.astype("<f4").tobytes())
def geom(head):
    w, h = head["width"], head["height"]
    s = head["sinks"][0]
    y, x = np.mgrid[0:h, 0:w]
    dx, dy = x + 0.5 - s["x"], y + 0.5 - s["y"]
    return dx, dy, np.hypot(dx, dy), s
def v_circ(r, M, Menc, racc=2.0):
    return np.sqrt(M * r ** 2 / (r ** 2 + racc ** 2) ** 1.5 + Menc / np.maximum(r, 1.0))
def strip_heat(src, dst):
    h, P = read(src)
    h["resume"]["flux"] = False; h["resume"]["rate"] = False
    write(dst, h, P[:14])
