from numba import njit
from fuzzyometry import bodies as fzb
from xyzcadrs import render_and_save
import math
RP=17.599695; RT=19.599695; RF=15.099695; RB=16.469288
Z0=17; INV_A=0.01645339; PSI_P=0.09012702
STEP=2*math.pi/Z0; KK=0.01522465; W=16.0; BR=5.1
@njit
def field(p):
    x, y, z, par = p
    if y < -W/2-1 or y > W/2+1 or x < -RT-1 or x > RT+1 or z < -RT-1 or z > RT+1:
        return 0
    if y < -W/2 or y > W/2:
        return 0
    r = math.sqrt(x*x + z*z)
    if r < BR:
        return 0
    if r > RT:
        return 0
    if r <= RF:
        return 1
    th = math.atan2(z, x) - KK*y
    q = th / STEP
    dlt = (q - math.floor(q + 0.5)) * STEP
    rr = r if r > RB else RB
    ar = math.acos(RB / rr)
    phi = PSI_P + INV_A - (math.tan(ar) - ar)
    if abs(dlt) <= phi:
        return 1
    return 0
render_and_save(field, "out.stl", 0.4)
