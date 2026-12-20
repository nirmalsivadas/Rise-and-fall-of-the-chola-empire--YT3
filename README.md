# The Chola Empire — From Early Kings to Its Fall

A seven-chapter documentary following the Cholas from the Kaveri delta to the naval expeditions across the Bay of Bengal and the decline of imperial power.

**[Download the film](projects/chola-empire/outputs/The_Chola_Empire_0c449b6b.mp4)** · [English subtitles](projects/chola-empire/reviews/gate_e/Chola_English.srt) · [YouTube thumbnail prompt](projects/chola-empire/documentation/THUMBNAIL_PROMPT.md)

The 4 min 29 s master uses 48 illustrations and 15 locked map animations. It contains 8,068 frames at 1920 × 1080 and 30 fps, an English stereo mix, the original mono narration as an alternate track, embedded chapters and visible English captions. The MP4 uses Git LFS. On GitHub, open the film link and choose **Download raw file**.

## Production records

- [Project registry](projects/chola-empire/project.json) and [shot manifest](projects/chola-empire/development/SHOT_MANIFEST.csv)
- [Approval ledger](projects/chola-empire/reviews/gate_e/Approval_ledger.md) and [locked maps](projects/chola-empire/production/geo/R6/locked/MAP_LOCK.json)
- [Technical report](projects/chola-empire/reports/gate_e/Report.md) and [delivery hash](projects/chola-empire/reports/gate_e/Master.json)
- Shot previews [1–21](projects/chola-empire/reviews/gate_e/Shots_1.jpg), [22–42](projects/chola-empire/reviews/gate_e/Shots_2.jpg), [43–63](projects/chola-empire/reviews/gate_e/Shots_3.jpg)

## Rebuild on Windows

Use Python 3.13, Git LFS, FFmpeg with libx264 and FFprobe on PATH. The renderer reads Baskerville Old Face, Georgia, Georgia Italic, Segoe UI Semibold and Palatino Linotype from the Windows fonts directory. From the root of a fresh checkout, run these commands in PowerShell.

```powershell
git lfs pull
python -m pip install -r requirements.txt
Set-Location projects/chola-empire
New-Item -ItemType Directory -Force -Path cache/assembly01,cache/gate_e | Out-Null
foreach ($pass in 'picture','sound','mux','verify') {
    python "production/assembly01/gate_e/$pass.py"
    if ($LASTEXITCODE -ne 0) { throw "Failed pass $pass" }
}
```

See the [render notes](projects/chola-empire/production/assembly01/gate_e/README.md) for incremental rebuilds. The renderer checks revision 24 timing against the approved revision 133 project. It reads the existing R6 clips directly. The one-time approval step is complete. The assembled film needs no QGIS installation.

## Snapshot scope

This export includes the shared pipeline code, Chola sources, narration, approvals, numbered checkpoints, final film and QA records. The CH001 benchmark clip and R6 reference reel are retained. It omits redundant working caches, backup bundles and preliminary film exports. Earlier review records may refer to local files from those stages. For GIS work, extract SR_LR.tif from the included [terrain archive](projects/chola-empire/production/geo/source/SR_LR.zip) into its own source directory.

Visual approval and technical QA are recorded separately from distribution rights. Consult the registry and [rights policy](ASSET_AND_RIGHTS_POLICY.md) before reuse or release.
