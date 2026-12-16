# Licensing scope and third-party material

Copyright (c) 2026 VU3HZW Digi Box contributors.

The repository's project-authored hardware designs and accompanying documentation are offered under [CERN-OHL-P-2.0](LICENSE). Project-authored Python utilities and GitHub release automation use [MIT](LICENSES/MIT.txt). Existing explicit licences take precedence for their files. This grant covers the contributors' own work; it does not relicense material owned by others.

## KiCad libraries

KiCad symbols and footprints embedded in the project or used as the basis for local library content originate from the KiCad library contributors. The upstream libraries use [CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt) with [KiCad's design exception](LICENSES/KiCad-library-exception.txt). Retain those terms for redistributed library collections or modifications. The exception allows designs made using the libraries to have their own licence.

Upstream: [KiCad library licence](https://www.kicad.org/libraries/license/), [symbols](https://gitlab.com/kicad/libraries/kicad-symbols), [footprints](https://gitlab.com/kicad/libraries/kicad-footprints).

## Project-authored 3D preview

The simplified J1/J2 connector model in `hardware/DigiBox.3dshapes/` and `hardware/tools/generate_pot_header_model.py` retain their explicit [CC0-1.0 dedication](LICENSES/CC0-1.0.txt). The model is an illustrative project-authored representation based on reference dimensions, not a redistributed manufacturer STEP model. See its [provenance](hardware/DigiBox.3dshapes/README.md).

## uBITX references and firmware excerpts

The radio schematic is a reference document from [HF Signals](https://www.hfsignals.com/). The Digi Box is a separate interface project and is not an official uBITX accessory.

`hardware/checks/simulation/system_control.cpp` contains uBITX v5 firmware fragments from [afarhan/ubitx_v5](https://github.com/afarhan/ubitx_v5), with a host test harness. That file retains its stated **GNU GPL v3** terms; it is not covered by the project utilities' MIT grant. The [GPL v3 text](LICENSES/GPL-3.0.txt) is included. These host tests do not emulate an entire radio or USB connection.

## Manufacturer documents and supplied templates

Datasheets, supplier reference images and supplied LionCircuits workbook templates retain their original copyright and terms. The project licences do not grant additional rights in those documents. Manufacturer names and part numbers identify the referenced products and do not imply endorsement.

## Historical tools

Earlier Git history contains a snapshot of project-local tools referenced in `skills.lock.json`, associated with [aklofas/kicad-happy](https://github.com/aklofas/kicad-happy). They are no longer tracked in the current tree. That historical third-party material retains its upstream notices and terms; the licences added for Digi Box do not retrospectively relicense it. Installed project-local skills and machine configuration remain excluded by `.gitignore`.
