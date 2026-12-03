# Front-panel pot connector preview

`JST_VH_B3P-VH_1x03_P3.96mm_Vertical.step` is a project-authored, simplified STEP model for the J1/J2 male headers in all three PCB variants. The referenced model is absent from the installed and upstream KiCad 3D library. Project-relative paths keep this preview available when the repository is moved; no Windows-wide library installation is required.

The model has three contacts at X = 0, 3.96 and 7.92 mm, with their centre lines on Y = 0. Model Y is opposite PCB footprint Y; Z = 0 is the board's top surface. Its 11.82 mm width, 8.5 mm maximum depth, 10.9 mm height and 3.7 mm tails follow the standard top-entry reference in [JST's VH drawing, page 3](https://www.jst-mfg.com/product/pdf/eng/eVH.pdf). Its XY outline follows the existing KiCad B3P-VH footprint.

Housing sections, latch details and 1.14 mm square contact cross-sections are simplified illustrative geometry. Small moulding details, chamfers, tolerances and the cable-side female housing are omitted. This is a visual placement reference, not a manufacturer model or a new physical-fit qualification. The existing PCB holes, pads, pin order and connector specification are unchanged.

Regenerate it with `python3 hardware/tools/generate_pot_header_model.py` in a Python environment containing `cadquery-ocp` (generated with 7.8.1.1). Viewing the saved STEP in KiCad needs no Python package. The project-authored model and generator are offered under CC0-1.0; no downloaded manufacturer CAD is redistributed.
