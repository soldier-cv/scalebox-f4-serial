#!/usr/bin/env python3
"""Bundle the Blender-exported GLB + Three.js r160 into one offline HTML.

No CDN / importmap: three.module.js, BufferGeometryUtils, GLTFLoader and
OrbitControls are concatenated into a single <script type="module">, their
ESM import lines removed. The GLB is inlined as base64.
"""
import base64
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
# 第三方库随本仓库自带，不依赖 sibling 仓库的 design/web
VENDOR = os.path.join(ROOT, "vendor")
THREE = os.path.join(VENDOR, "three.module.js")
GEOUTIL = os.path.join(VENDOR, "BufferGeometryUtils.js")
GLTF = os.path.join(VENDOR, "GLTFLoader.js")
ORBIT = os.path.join(VENDOR, "OrbitControls.js")
APP = os.path.join(ROOT, "src", "app.js")
SHELL = os.path.join(ROOT, "src", "shell.html")
LAYOUT = os.path.join(ROOT, "layout.json")
GLB = os.path.join(ROOT, "scene.glb")
OUT = os.path.join(ROOT, "ScaleBox-F4串口版-盒子开孔效果图.html")


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def strip_imports(src):
    # import { ... } from '...';  (may span lines)
    return re.sub(r"import\s*\{[^}]*\}\s*from\s*['\"][^'\"]+['\"];?\s*", "", src)


def wrap(src, exports):
    """Isolate an addon so its module-scope consts don't collide with three's."""
    body = strip_imports(src)
    # export statements are illegal inside an IIFE; addons are exposed via window
    body = re.sub(r"export\s*\{[^}]*\}\s*;?", "", body)
    body = re.sub(r"\bexport\s+(?=(function|const|class|let|var)\b)", "", body)
    tail = "\n".join("window.%s = %s;" % (e, e) for e in exports)
    return "(function(){\n" + body + "\n" + tail + "\n})();\n"


three = read(THREE)
idx = three.rfind("export {")
if idx < 0:
    raise RuntimeError("no trailing export list in three.module.js")
three = three[:idx] + "const THREE = " + three[idx:].replace("export {", "{", 1) + "\n"

geoutil = wrap(read(GEOUTIL), ["toTrianglesDrawMode"])
gltf = wrap(read(GLTF), ["GLTFLoader"]).replace("toTrianglesDrawMode(", "window.toTrianglesDrawMode(")
orbit = wrap(read(ORBIT), ["OrbitControls"])

lib = "\n".join([three, geoutil, gltf, orbit])
app = read(APP)
if "</script" in (lib + app).lower():
    raise RuntimeError("script contains a closing script tag")

with open(GLB, "rb") as f:
    b64 = base64.b64encode(f.read()).decode("ascii")

html = (read(SHELL)
        .replace("__LAYOUT_JSON__", read(LAYOUT).strip())
        .replace("__GLB_BASE64__", b64)
        .replace("__THREE_CODE__", lib)
        .replace("__APP_CODE__", app))
with open(OUT, "w", encoding="utf-8") as f:
    f.write(html)
print("WROTE", OUT, len(html), "chars; GLB", len(b64), "base64 chars")
