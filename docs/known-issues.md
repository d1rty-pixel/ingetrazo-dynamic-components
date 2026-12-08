# Known issues

Open points and limits. See also [Limits](manual.md#limits).

## IngeTrazo's own dynamic components (0.6.4)

IngeTrazo 0.6.4 has dynamic components of its own in core (`core/dynamic`, PR [#1617](https://github.com/ingelibre/ingetrazo/pull/1617)). Its `formula.py` and `messages.py` are this extension's, adapted; the rest comes from moominot's *dc_tools*. Where each feature should live is asked in [ingelibre/ingetrazo#1854](https://github.com/ingelibre/ingetrazo/issues/1854) (opened 2026-12-08).

- **Overlap.** Core stores its data in `ext["skp_dc_import"]` in the layout of .skp dynamic components, lengths in inches; this extension uses `ext["dynamic_components"]` and the definitions in `plugin_data`. Core also has nested dynamic components, .skp round trips and openings that follow a component's new size. It has no generators, no cutters, no shared definitions, no `show_if`, sections or `min`/`max`, no live layout during a Scale drag and no Bake.
- **The two engines fight over one group.** On a component made dynamic here, core's Properties ▸ Component options offers **Attributes… → Make dynamic**. The group is swapped for a copy with the same uid that carries both records. Core moves its axes to the lower corner of its contents; this extension's document hook (`binding.settle`) moves them back outside the undo stack. A formula set in core's Attributes window (for example a part's `LenX`) is applied by core and overwritten by this extension's layout at the next document change, while core keeps the formula. Undoing every step restores the group. Asked of core in #1854: leave groups with `ext["dynamic_components"]` alone, or let an engine claim a group.
- **Open bug of ours, to fix: `binding.settle` writes a scale into the component.** `settle` takes the offset that most parts show between where they are and where the definition puts them, as the matrix the host pushed down into them while the group was open, and moves it back up. On a tie it takes the first one, and it accepts an offset with a scale in it. After core has resized one part (above), the board and the side disagree 1:1, and `settle` writes the board's scale (0.508 / 1.5 = 0.3387 on X) into the instance's matrix; the side lands at 0.508 instead of 1.5. Fix: move a matrix back up only when every part agrees and the matrix is a rigid motion (no scale), with a regression test that runs on 0.6.3.3 as well.
- **Formula engines diverge.** Core's copy of `formula.py` has two changes: a part name before `!` may contain spaces (`Vertical 1!LenX`), and only a positive number, or text that reads as one, is true (`IF(-1, a, b)` gives `b`), as in .skp files. Here every number other than 0 is true. The test suite passes with either engine. Open decision: adopt the two changes here, or use `core.dynamic.formula` directly (needs IngeTrazo 0.6.4 as the minimum and a change to the layering rule in [contract.md](contract.md)).
- **Checked against 0.6.4.2.** The test suite (431 tests) passes against IngeTrazo `main` at `7f8adf53` (0.6.4.2) without changes, on 2026-12-08. The Extension API did not change; the private names of `ScaleTool` that `scale_preview.py` uses are still there; the host still pushes a group's matrix into its parts when the group is opened, so `settle` is still needed.

## Behaviour that is not verified against SketchUp

- The order of rotations (`RotZ·RotY·RotX`) and the meaning of `Copies` (N extra copies) follow SketchUp from memory and are not checked against real files.
- Several of SketchUp's functions are missing; the list is in [sketchup-functions.md](sketchup-functions.md). The screenshot it is based on shows only part of SketchUp's list.

## Scaling is two undo steps

Scaling an instance and the move of that scale into `LenX/Y/Z` are two undo steps.

## Components made before they carried their definition

A component made with a version before 0.1.0 does not carry its definition; copied into another document it behaves like a plain component. Make it again with a current version.

## One level of parts

Parts of a dynamic component are its direct groups. A dynamic component inside a dynamic component is not evaluated.

## Generated boards

- No notches over a corner and no rotated cutters; a groove must run along a whole board and stay clear of the board's sides.
- A divider in the example cabinet has no groove for the back panel; it stops in front of the panel.
- A baked cabinet is plain boards: changing one compartment afterwards is a hand edit.

## The live scale relies on the Scale tool's internals

From IngeTrazo 0.6.3 the Scale tool previews a drag through a matrix and changes the model only on release. For a dynamic component the extension switches the drag back to the tool's live path (`scale_preview.py`), using private names of `tools.scale.ScaleTool`; if a host release renames them, the drag shows the component stretched until the release, and the result after the release is still right. A public hook (for example a callback that adjusts the preview per group) would remove this.

## Newton

Interplay with Newton's *Keep the pose on reset* is not handled yet.

## Translations

German, Spanish and French only; everything else shows in English. The translations of the UI were written with a machine and are not reviewed by native speakers.
