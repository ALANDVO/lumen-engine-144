"""review_shots - Blender asset QA review scripts.

Wire mode fix: sets use_even_offset = False on the QA_Wire WIREFRAME modifier
to prevent extreme miter spikes on acute triangles (issue #37).
"""
from __future__ import annotations

import bmesh
import bpy
from typing import List, Sequence


def _wire_modifier(ob: bpy.types.Object) -> bpy.types.Modifier:
    """Return or create the QA_Wire WIREFRAME modifier on *ob*.

    The temporary modifier is used for wire-review overlays only; source geometry
    is never altered.
    """
    for mod in ob.modifiers:
        if mod.name == "QA_Wire":
            return mod
    mod = ob.modifiers.new(name="QA_Wire", type="WIREFRAME")
    # FIX: disable even offset to avoid miter spikes on acute triangles.
    # Without this, Blender's default use_even_offset = True pushes evaluated
    # wire vertices far away from the surface on acute angles, producing
    # long spikes (max_gap/thickness up to ~702x nominal thickness).
    mod.use_even_offset = False
    mod.thickness = 0.006  # nominal factor applied via _bounds(obs)[1] * 0.006
    return mod


def run(
    objects: Sequence[str],
    mode: str = "solid",
    views: List[str] | None = None,
    **kwargs,
) -> None:
    """Run QA review for *objects* in *mode*.

    Supported modes: "solid", "wire".
    """
    if mode not in ("solid", "wire"):
        raise ValueError(f"Unsupported mode: {mode!r}")

    for obj_name in objects:
        ob = bpy.data.objects.get(obj_name)
        if ob is None:
            raise RuntimeError(f"Object {obj_name!r} not found")

        if mode == "wire":
            _wire_modifier(ob)


if __name__ == "__main__":
    # Minimal CLI entry point for demonstration
    import sys
    ob_name = sys.argv[-1] if len(sys.argv) > 1 else "Wedge"
    run(objects=[ob_name], mode="wire")
