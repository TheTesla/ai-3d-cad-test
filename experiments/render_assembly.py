"""Multi-part assembly renderer (VTK offscreen, run under xvfb-run) and figure composer."""
from __future__ import annotations
import os, sys
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import render_figures as rf


def _hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def render_multi(items, bounds=None, size=(900, 650), direction=(1.0, -1.35, 0.85), opacity=None):
    """items: list of (stl_path, hex_color). Returns PIL image with transparent/white background."""
    vtk, vtk_to_numpy, _reader, _mapper, _actor, _ren, _win, _w2i = rf.vtk_init()
    ren = vtk.vtkRenderer()
    ren.SetBackground(1, 1, 1)
    for path, color in items:
        reader = vtk.vtkSTLReader()
        reader.SetFileName(path)
        reader.Update()
        mapper = vtk.vtkPolyDataMapper()
        mapper.SetInputConnection(reader.GetOutputPort())
        actor = vtk.vtkActor()
        actor.SetMapper(mapper)
        r, g, b = _hex_to_rgb(color)
        prop = actor.GetProperty()
        prop.SetColor(r, g, b)
        prop.SetAmbient(0.32)
        prop.SetDiffuse(0.68)
        prop.SetSpecular(0.15)
        prop.SetSpecularPower(25)
        if opacity is not None:
            prop.SetOpacity(opacity)
        ren.AddActor(actor)
    win = vtk.vtkRenderWindow()
    win.SetOffScreenRendering(1)
    win.AddRenderer(ren)
    win.SetSize(*size)
    if bounds is None:
        bounds = ren.ComputeVisiblePropBounds()
    b = list(np.ravel(np.asarray(bounds, dtype=float)))
    (x0, x1), (y0, y1), (z0, z1) = ((b[0], b[1]), (b[2], b[3]), (b[4], b[5]))
    cx, cy, cz = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
    diag = float(np.linalg.norm([x1 - x0, y1 - y0, z1 - z0]))
    cam = ren.GetActiveCamera()
    cam.ParallelProjectionOn()
    cam.SetFocalPoint(cx, cy, cz)
    d = np.array(direction, dtype=float)
    d = d / np.linalg.norm(d)
    cam.SetPosition(cx + d[0] * diag * 2.5, cy + d[1] * diag * 2.5, cz + d[2] * diag * 2.5)
    cam.SetViewUp(0, 0, 1)
    cam.SetParallelScale(diag * 0.56)
    ren.ResetCameraClippingRange()
    win.Render()
    w2i = vtk.vtkWindowToImageFilter()
    w2i.SetInput(win)
    w2i.SetInputBufferTypeToRGB()
    w2i.ReadFrontBufferOff()
    w2i.Modified()
    w2i.Update()
    img = w2i.GetOutput()
    w, h, _ = img.GetDimensions()
    arr = vtk_to_numpy(img.GetPointData().GetScalars()).reshape(h, w, 3)[::-1].copy()
    return Image.fromarray(arr)


def compose_grid(tiles, cols, out_path, title=None, subtitle=None, foot=None, pad=16, cell=(900, 650)):
    """tiles: list of (label, PIL.Image)."""
    rows = (len(tiles) + cols - 1) // cols
    label_h = 30
    width = pad + cols * (cell[0] + pad)
    head = 86 if (title or subtitle) else pad
    height = head + rows * (cell[1] + label_h + pad) + (46 if foot else pad)
    img = Image.new("RGB", (width, height), (255, 255, 255))
    d = ImageDraw.Draw(img)
    if title:
        d.text((pad, 16), title, font=rf.FONT(24, True), fill=rf.DARK)
    if subtitle:
        d.text((pad, 50), subtitle, font=rf.FONT(14), fill=(80, 80, 80))
    for i, (label, tile) in enumerate(tiles):
        r, c = divmod(i, cols)
        x = pad + c * (cell[0] + pad)
        y = head + r * (cell[1] + label_h + pad)
        d.text((x + 4, y), label, font=rf.FONT(16, True), fill=rf.DARK)
        img.paste(tile, (x, y + label_h))
        d.rectangle((x, y + label_h, x + cell[0] - 1, y + label_h + cell[1] - 1), outline=(215, 215, 215))
    if foot:
        d.text((pad, height - 34), foot, font=rf.FONT(13), fill=(70, 70, 70))
    img.save(out_path, optimize=True)
    print("wrote", out_path, img.size)
    return out_path
