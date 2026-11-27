"""Keep the live layout while the Scale tool drags a dynamic component.

IngeTrazo 0.6.3 draws a group that the Scale tool drags through a preview
matrix and leaves the model untouched until the release. A dynamic
component then shows stretched for the whole drag (boards scaled in their
thickness), because the layout that keeps parts at their size runs only when
the model changes. The tool still has the path it took before 0.6.3: write
the scale into the group's placement on every move. For a drag that holds a
dynamic component this module switches the tool back to that path on its
first preview frame; the host then reports every frame as a document change
and the extension lays the parts out as on older hosts. Any other drag keeps
the fast preview.

This reaches into the Scale tool's private state; every name is checked
first, and without one of them the drag keeps the host's preview.
"""
from __future__ import annotations

import logging

from PySide6.QtGui import QMatrix4x4

_log = logging.getLogger(__name__)

_NEEDED = ("_groups", "_vp_preview", "_capture_originals", "_orig_v", "_orig_x")


def install(viewport, wants) -> None:
    """Watch ``viewport``'s groups preview; ``wants(group)`` says whether a
    dragged group needs the live layout. Safe to call again."""
    if viewport is None or getattr(viewport, "_dynamic_components_scale", False):
        return
    original = getattr(viewport, "set_groups_preview_matrix", None)
    if original is None or not hasattr(viewport, "end_groups_preview"):
        return      # before 0.6.3: the tool writes the model anyway

    def set_groups_preview_matrix(m):
        try:
            if _switch(viewport, m, wants):
                return
        except Exception as exc:  # noqa: BLE001 - never break the drag
            _log.warning("Dynamic component scale preview: %s", exc)
        original(m)

    viewport.set_groups_preview_matrix = set_groups_preview_matrix
    viewport._dynamic_components_scale = True


def _switch(viewport, m, wants) -> bool:
    try:
        from tools.scale import ScaleTool
    except ImportError:
        return False
    tool = getattr(viewport, "active_tool", None)
    if not isinstance(tool, ScaleTool) or not all(hasattr(tool, n) for n in _NEEDED):
        return False
    if not tool._vp_preview or not any(wants(g) for g in tool._groups or ()):
        return False
    viewport.end_groups_preview()
    tool._vp_preview = False
    tool._capture_originals(viewport)       # the model is still unscaled
    m = QMatrix4x4(m)
    for mesh, v, p0 in tool._orig_v:
        mesh.move_vertex(v, m.map(p0) - v.position)
    for group, x0 in tool._orig_x:
        group.xform = m * x0
    viewport.scene.version += 1
    return True
