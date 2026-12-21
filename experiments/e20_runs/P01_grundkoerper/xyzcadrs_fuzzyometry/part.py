from numba import njit
from fuzzyometry import bodies as fzb
from xyzcadrs import render_and_save
@njit
def field(p):
    x, y, z, par = p
    if x < -192 or x > 47 or y < -47 or y > 47 or z < -2 or z > 86:
        return 0
    solid = ((-125 <= x <= 45) and (-45 <= y <= 45) and (0 <= z <= 14))
    solid = solid or ((-125 <= x <= -100) and (-45 <= y <= 45) and (0 <= z <= 84))
    r2t = y*y + (z-47)*(z-47)
    solid = solid or ((-190 <= x <= -125) and r2t <= 256.0)
    if not solid:
        return 0
    for sy in (32.0, -32.0):
        if ((-126 <= x <= -100) and ((y-sy)*(y-sy) + (z-22)*(z-22) <= 49.0)):
            return 0
    if ((-126 <= x <= -99) and (y*y + (z-47)*(z-47) <= 72.25)):
        return 0
    if ((-121 <= x <= -105) and (y*y + (z-47)*(z-47) <= 229.5225)):
        return 0
    if ((-189 <= x <= -125) and (y*y + (z-47)*(z-47) <= 182.25)):
        return 0
    for fx in (-80.0, 25.0):
        for sy in (32.0, -32.0):
            if ((-1 <= z <= 15) and ((x-fx)*(x-fx) + (y-sy)*(y-sy) <= 20.25)):
                return 0
    for sy in (30.0, -30.0):
        if ((-114.2 <= x <= -99.7) and ((y-sy)*(y-sy) + (z-54)*(z-54) <= 10.89)):
            return 0
    return 1
render_and_save(field, "out.stl", 0.35)
