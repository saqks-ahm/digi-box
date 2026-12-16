# PCB releases

Each assembly variant has its own tag and GitHub prerelease. These are design downloads; they do not constitute a fabrication order or physical prototype qualification.

| Tag | Project | Outline |
|---|---|---|
| `v1.0-mixed` | `hardware/digi_box.kicad_pro` | 100 × 80 mm |
| `v1.0-through-hole` | `hardware/through_hole/digi_box_tht.kicad_pro` | 120 × 90 mm |
| `v1.1-minimal-through-hole` | `hardware/minimal_through_hole/digi_box_minimal_tht.kicad_pro` | 120 × 90 mm |

## What users download

Each release attaches six files: the existing reviewed Gerber/drill ZIP, schematic PDF, PCB layout PDF, a complete main-PCB BOM CSV, `release_manifest.json` and `SHA256SUMS.txt`. The automatically generated GitHub source ZIP contains all native KiCad projects and their shared libraries. Keeping the complete source tree prevents broken relative library/model paths.

The main-PCB BOM includes headers and other board positions. It excludes modules, panel pots/LEDs/switches, battery, wiring, enclosure and mounting hardware. An unspecified MPN stays unspecified. The mixed board's separate LionCircuits XLSX files are assembly-specific; they remain in the source tree, with their original scope.

The packager copies existing manufacturing files; it does not regenerate copper or choose replacement components. It validates source hashes, retained native checks and ZIP integrity. Run the repository audit before packaging as well.

## Prepare and inspect locally

```bash
python3 hardware/tools/check_project.py
python3 hardware/tools/package_release.py --tag v1.0-mixed --output-dir dist/v1.0-mixed
python3 hardware/tools/package_release.py --tag v1.0-through-hole --output-dir dist/v1.0-through-hole
python3 hardware/tools/package_release.py --tag v1.1-minimal-through-hole --output-dir dist/v1.1-minimal-through-hole
```

Generated `dist/` assets are ignored. Confirm the correct board size, component list and Gerber ZIP for each package. Within an asset directory, `sha256sum -c SHA256SUMS.txt` verifies every attached design file and manifest.

## Publish on GitHub

The release workflow runs when one of the three tags is pushed. It checks out the tagged source, runs the portable audit, creates the selected package and publishes it as a **prerelease**. The workflow uses GitHub's built-in token with repository-content write permission; no personal access token is stored in the project.

Push the prepared main branch first. Create annotated tags at the reviewed commit and push the tags one at a time so GitHub creates an event for each:

```bash
git push origin main
git tag -a v1.0-mixed -m "Digi Box v1.0 mixed assembly prototype release"
git tag -a v1.0-through-hole -m "Digi Box v1.0 through-hole prototype release"
git tag -a v1.1-minimal-through-hole -m "Digi Box v1.1 minimal through-hole prototype release"
git push origin v1.0-mixed
git push origin v1.0-through-hole
git push origin v1.1-minimal-through-hole
```

The repository must have GitHub Actions enabled. Review each workflow run and its six published assets before announcing the releases. Existing releases are not overwritten automatically. An unpublished failed run can be retried from Actions; the manual workflow also accepts one of the existing release tags. If an interrupted publish left a draft, inspect that draft before retrying rather than moving a released tag.

Publishing releases does not change repository visibility. Make the repository public separately when you are ready. A public repository also exposes reachable Git history; `.gitignore` only prevents future tracking. Historical project-local tools retain their own terms as described in [the third-party notice](../THIRD_PARTY.md).

For future PCB revisions, add a distinct tag/configuration and release note, then regenerate and verify the affected CAD-derived outputs. Never replace an old tag's manufacturing files with files for a new circuit or footprint revision.
