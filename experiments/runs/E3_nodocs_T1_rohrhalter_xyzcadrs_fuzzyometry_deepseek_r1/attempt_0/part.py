import math
import os
import struct
import tempfile
import inspect

# Parameter (mm)
PLATE_X = 40.0
PLATE_Y = 30.0
PLATE_Z = 4.0
PLATE_HX = PLATE_X / 2.0
PLATE_HY = PLATE_Y / 2.0
PLATE_Z0 = 0.0
PLATE_Z1 = PLATE_Z

RING_CENTER_Z = 18.0
RING_R_OUT = 15.0
RING_R_IN = 10.0
RING_Y_HALF = 8.0

HOLE_D = 4.5
HOLE_R = HOLE_D / 2.0
HOLE_X = 15.0

PITCH = 0.4

# Sampling domain with margin around the part
MARGIN = 1.0
XMIN = -PLATE_HX - MARGIN
XMAX = PLATE_HX + MARGIN
YMIN = -PLATE_HY - MARGIN
YMAX = PLATE_HY + MARGIN
ZMIN = PLATE_Z0 - MARGIN
ZMAX = RING_CENTER_Z + RING_R_OUT + MARGIN

OUT_FILE = "out.stl"


def box_sdf(x, y, z, hx, hy, hz, cz):
    dx = abs(x) - hx
    dy = abs(y) - hy
    dz = abs(z - cz) - hz
    qx = max(dx, 0.0)
    qy = max(dy, 0.0)
    qz = max(dz, 0.0)
    return math.sqrt(qx * qx + qy * qy + qz * qz) + min(max(dx, dy, dz), 0.0)


def sdf(x, y, z):
    # Grundplatte: x in [-20,20], y in [-15,15], z in [0,4]
    d_plate = box_sdf(x, y, z, PLATE_HX, PLATE_HY, PLATE_Z / 2.0, PLATE_Z / 2.0)

    # Zwei Montagebohrungen durch die Platte (nur Platte, nicht Ring)
    r1 = math.sqrt((x - HOLE_X) ** 2 + y * y) - HOLE_R
    r2 = math.sqrt((x + HOLE_X) ** 2 + y * y) - HOLE_R
    d_holes = min(r1, r2)
    d_plate_with_holes = max(d_plate, -d_holes)

    # Klemmring: Hohlzylinder, Achse parallel Y durch (x=0, z=18)
    rad = math.sqrt(x * x + (z - RING_CENTER_Z) ** 2)
    d_ring_radial = max(rad - RING_R_OUT, RING_R_IN - rad)
    d_ring_y = abs(y) - RING_Y_HALF
    d_ring = max(d_ring_radial, d_ring_y)

    # Vereinigung Platte + Ring
    return min(d_plate_with_holes, d_ring)


def stl_bbox(path):
    try:
        with open(path, "rb") as f:
            data = f.read()
        if len(data) < 20:
            return None
        verts = []
        if data[:5].lower() == b"solid" and b"facet" in data[:2048]:
            for line in data.decode("ascii", errors="ignore").splitlines():
                s = line.strip()
                if s.startswith("vertex"):
                    parts = s.split()
                    if len(parts) >= 4:
                        verts.append((float(parts[1]), float(parts[2]), float(parts[3])))
        else:
            if len(data) < 84:
                return None
            n = struct.unpack_from("<I", data, 80)[0]
            if len(data) < 84 + n * 50:
                return None
            for i in range(n):
                vals = struct.unpack_from("<12fH", data, 84 + i * 50)
                verts.append((vals[3], vals[4], vals[5]))
                verts.append((vals[6], vals[7], vals[8]))
                verts.append((vals[9], vals[10], vals[11]))
        if not verts:
            return None
        xs = [v[0] for v in verts]
        ys = [v[1] for v in verts]
        zs = [v[2] for v in verts]
        return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))
    except Exception:
        return None


def bbox_matches(path):
    bb = stl_bbox(path)
    if bb is None:
        return False
    xmin, xmax, ymin, ymax, zmin, zmax = bb
    dx = xmax - xmin
    dy = ymax - ymin
    dz = zmax - zmin
    tol = 1.2
    return (
        abs(dx - PLATE_X) <= tol
        and abs(dy - PLATE_Y) <= tol
        and abs(dz - (RING_CENTER_Z + RING_R_OUT - PLATE_Z0)) <= tol
        and abs(xmin - (-PLATE_HX)) <= tol
        and abs(xmax - PLATE_HX) <= tol
        and abs(ymin - (-PLATE_HY)) <= tol
        and abs(ymax - PLATE_HY) <= tol
        and abs(zmin - PLATE_Z0) <= tol
        and abs(zmax - (RING_CENTER_Z + RING_R_OUT)) <= tol
    )


def attempt(render, fn, call, label):
    fd, tmp = tempfile.mkstemp(suffix=".stl", dir=".")
    os.close(fd)
    try:
        os.remove(tmp)
    except OSError:
        pass
    try:
        call(fn, tmp)
    except Exception:
        try:
            if os.path.exists(tmp):
                os.remove(tmp)
        except OSError:
            pass
        return False
    ok = os.path.exists(tmp) and os.path.getsize(tmp) > 84 and bbox_matches(tmp)
    if ok:
        try:
            os.replace(tmp, OUT_FILE)
        except OSError:
            return False
        return True
    try:
        if os.path.exists(tmp):
            os.remove(tmp)
    except OSError:
        pass
    return False


def make_signature_call(render):
    try:
        sig = inspect.signature(render)
    except Exception:
        return None
    params = list(sig.parameters.values())
    if not params:
        return None
    names = [p.name.lower() for p in params]
    if any(n in ("args", "kwargs") for n in names):
        return None

    def value_for(name, fn, out):
        n = name.lower()
        if n in ("f", "func", "function", "callback", "sdf") or n.startswith("f_"):
            return True, fn
        if any(k in n for k in ("pitch", "res", "step", "voxel", "grid", "eps")):
            return True, PITCH
        if any(k in n for k in ("filename", "file", "path", "out", "output")):
            return True, out
        if n in ("origin", "min", "lower", "pmin", "start", "xyzmin"):
            return True, (XMIN, YMIN, ZMIN)
        if n in ("size", "dim", "dims", "extent", "whd"):
            return True, (XMAX - XMIN, YMAX - YMIN, ZMAX - ZMIN)
        if n in ("max", "upper", "pmax", "end", "xyzmax"):
            return True, (XMAX, YMAX, ZMAX)
        if n in ("xmin", "x_min", "x0", "xlow"):
            return True, XMIN
        if n in ("xmax", "x_max", "x1", "xhigh"):
            return True, XMAX
        if n in ("ymin", "y_min", "y0", "ylow"):
            return True, YMIN
        if n in ("ymax", "y_max", "y1", "yhigh"):
            return True, YMAX
        if n in ("zmin", "z_min", "z0", "zlow"):
            return True, ZMIN
        if n in ("zmax", "z_max", "z1", "zhigh"):
            return True, ZMAX
        return False, None

    # Validate all required params are mappable
    for p in params:
        if p.default is inspect.Parameter.empty:
            ok, _ = value_for(p.name, lambda x, y, z: 0.0, "out.stl")
            if not ok:
                return None

    def call(fn, out):
        pos = []
        kw = {}
        for p in params:
            ok, val = value_for(p.name, fn, out)
            if not ok:
                if p.default is inspect.Parameter.empty:
                    raise TypeError("Unmapped required parameter")
                continue
            if p.kind == inspect.Parameter.POSITIONAL_ONLY:
                pos.append(val)
            elif p.kind == inspect.Parameter.KEYWORD_ONLY:
                kw[p.name] = val
            else:
                pos.append(val)
                # In case the binding is positional-only despite signature metadata
        render(*pos, **kw)

    return call


def main():
    try:
        import xyzcadrs
    except Exception as exc:
        raise RuntimeError("xyzcadrs nicht verfügbar") from exc

    render = getattr(xyzcadrs, "render", None)
    if render is None:
        for n in dir(xyzcadrs):
            if "render" in n.lower():
                render = getattr(xyzcadrs, n)
                break
    if render is None:
        raise RuntimeError("Keine render-Funktion in xyzcadrs gefunden")

    # Funktionsvarianten: SDF-Konvention und boolesche Konvention
    def f_float_neg(x, y, z):
        return sdf(x, y, z)

    def f_float_pos(x, y, z):
        return -sdf(x, y, z)

    def f_bool_true_inside(x, y, z):
        return sdf(x, y, z) < 0.0

    def f_bool_false_inside(x, y, z):
        return sdf(x, y, z) > 0.0

    func_variants = [
        ("sdf_neg", f_float_neg),
        ("sdf_pos", f_float_pos),
        ("bool_true_inside", f_bool_true_inside),
        ("bool_false_inside", f_bool_false_inside),
    ]

    # Optional: Konvention aus Docstring ableiten
    doc = (getattr(render, "__doc__", "") or "").lower()
    if "positive" in doc and ("inside" in doc or "solid" in doc):
        func_variants = [func_variants[1], func_variants[0]] + func_variants[2:]

    call_patterns = []

    sig_call = make_signature_call(render)
    if sig_call is not None:
        call_patterns.append(("signature", sig_call))

    def p_tuple_minmax(fn, out):
        render(fn, PITCH, (XMIN, YMIN, ZMIN), (XMAX, YMAX, ZMAX), out)

    def p_flat_minmax(fn, out):
        render(fn, PITCH, XMIN, YMIN, ZMIN, XMAX, YMAX, ZMAX, out)

    def p_flat_axis_order(fn, out):
        render(fn, PITCH, XMIN, XMAX, YMIN, YMAX, ZMIN, ZMAX, out)

    def p_tuple_origin_size(fn, out):
        render(fn, PITCH, (XMIN, YMIN, ZMIN), (XMAX - XMIN, YMAX - YMIN, ZMAX - ZMIN), out)

    def p_flat_axis_kw(fn, out):
        render(fn, PITCH, XMIN, XMAX, YMIN, YMAX, ZMIN, ZMAX, filename=out)

    def p_flat_minmax_kw(fn, out):
        render(fn, PITCH, XMIN, YMIN, ZMIN, XMAX, YMAX, ZMAX, filename=out)

    call_patterns.extend([
        ("tuple_minmax", p_tuple_minmax),
        ("flat_minmax", p_flat_minmax),
        ("flat_axis_order", p_flat_axis_order),
        ("tuple_origin_size", p_tuple_origin_size),
        ("flat_axis_kw", p_flat_axis_kw),
        ("flat_minmax_kw", p_flat_minmax_kw),
    ])

    for pname, call in call_patterns:
        for fname, fn in func_variants:
            if attempt(render, fn, call, f"{pname}:{fname}"):
                return

    raise RuntimeError("Rendering mit xyzcadrs fehlgeschlagen")


if __name__ == "__main__":
    main()
