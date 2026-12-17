# Contributing to Digi Box

Please identify the exact board in an issue or pull request: full mixed v1.0, full through-hole v1.0, minimal through-hole v1.1, or DigiBox Simplified. The reduced circuits have different connections; results from one variant do not automatically apply to the others.

## Hardware changes

Edit the native KiCad schematic and PCB. Keep changes focused and describe the problem, the resulting behaviour and the checks performed. Update the component records, affected drawings, manufacturing files and source/output verification records when relevant. Preserve the separation between PC and radio circuitry.

A clean ERC/DRC result demonstrates consistency with the saved design rules. State separately whether a change has been measured on a physical prototype. Describe the radio, modules, power sources and test conditions when reporting compatibility or performance.

## Documentation and tools

Use clear language and keep variant-specific instructions beside their project. Avoid committing machine-specific paths, editor state, credentials, temporary downloads or duplicate generated previews. Preserve third-party notices and existing explicit file licences.

Run `python3 hardware/tools/check_project.py` after changes. The CAD-specific export/check tools default to the original mixed board; read [their guide](hardware/tools/README.md) before using them on another variant. A documentation-only change does not require regenerating untouched PCB manufacturing files.

Release packages are generated into ignored `dist/` directories with [the release packager](hardware/tools/package_release.py). Read [the release guide](.github/RELEASING.md) before publishing a tag. A source release does not imply prototype or fabrication qualification.

Contributions to project-authored files should use the existing licence for those files. Do not add third-party material without preserving its applicable licence and attribution.
