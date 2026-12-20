# Start a production

Use PowerShell here with Python 3.11+ and jsonschema from requirements.txt. FFmpeg and FFprobe must be on PATH. SVG uses Inkscape. This computer already passed the local fixture. Use trusted local inputs and never store secrets in the manifest.

```powershell
Set-Location 'C:\Users\Nirmal\Social Media\Universal Video Production Pipeline'
python pipeline.py projects/rivers new "How rivers shape cities" --audience "Curious adults" --platform Shorts --preset shorts --style "Illustrated maps"
python pipeline.py projects/rivers status
Copy-Item projects/rivers/project.json projects/rivers/edit.json
```

Choose a fresh directory for each project. Use --preset wide --platform YouTube for 1920×1080 or edit the profile for another platform. Presets are independent of platform labels. Use test for 360×640 previews. All dimensions must be even and match aspect. Files are UTF-8 JSON. See examples/magadha/project.json for a populated manifest and schemas for field definitions. Use only the content fields from the example. Its approvals and rights are simulated.

Edit edit.json in your editor. First populate sources and claims, for example the following fragment with your actual source details and a verified locator. Mark checked true only after verification.

```json
{
  "sources": {"sourceA":{"title":"Original report","url":"research/report.pdf"}},
  "claims": {"claimA":{"text":"Enter the precise claim","checked":false,"uncertainty":"Describe limitations","citations":[{"source":"sourceA","locator":"page 3"}]}}
}
```

```powershell
python pipeline.py projects/rivers edit projects/rivers/edit.json
python pipeline.py projects/rivers run A
python pipeline.py projects/rivers approve A "Reviewer name and evidence after checking"
python pipeline.py projects/rivers resume
```

Refresh your edit copy from project.json after every CLI mutation. Keep id, privateTest, version, revision, assets, history, decisions and qa intact. Duration is computed. Fill editorial, style, shots, order, audio, publishing and analytics as production progresses. Use [silent] as narration for intentionally unvoiced work. Edit the script and spoken text separately. Never copy bracketed delivery cues into captions.

## Assets and timeline

Example commands assume the named source files and documented rights exist. Use unknown when clearance is pending. Reimport with accurate evidence when cleared. Accept only after inspecting the actual version.

```powershell
python pipeline.py projects/rivers add opening art.png --source "Original drawing" --rights "ledger R01" --scope cleared
python pipeline.py projects/rivers accept opening
python pipeline.py projects/rivers shot intro --file shot.json
python pipeline.py projects/rivers shot detail --file shot.json --before intro
python pipeline.py projects/rivers shot intro --before detail
python pipeline.py projects/rivers shot detail --remove
python pipeline.py projects/rivers replace opening revised.png --source "Revision 2" --rights "ledger R02" --scope cleared --authorize
python pipeline.py projects/rivers accept opening --final
python pipeline.py projects/rivers rights
```

Using --file with an existing ID replaces its metadata in place. Change asset to replace media in just one shot sharing an asset. Replacing the binding updates every use. Re-anchor audio before removing its anchor. Use full-canvas transparent raster or self-contained SVG overlays in layers, back to front. Visuals center-crop to fill. Review cropping. Motion supports still and push with differential layer zoom. Transitions support cut and fade-in.

Register audio with add and accept. A sample audio field follows. Offsets are nonnegative seconds from the shot start, trim is seconds into the source and gain is linear. Use different IDs for voice, music, effect and sync tracks.

```json
{"audio":{"lead":{"role":"voice","asset":"voiceTake","anchor":"intro","offset":0,"trim":0,"gain":0.8}}}
```

## Rendering and decisions

Use run LETTER and approve LETTER "reviewer and evidence" in A–H order. Validate checks structure only. Resume performs the first pending validation, rendering as needed at F, then waits for approval. Reject blocks automatic resume. Explicit run and approve after correction. Waive records an owner-authorized exception and skips that check. A waiver cannot create missing media. Use only when justified and never to bypass required permissions.

```powershell
python pipeline.py projects/rivers validate
python pipeline.py projects/rivers reject B "Revise opening"
python pipeline.py projects/rivers status
python pipeline.py projects/rivers render
python pipeline.py projects/rivers qa
python pipeline.py projects/rivers approve F "Reviewer and actual playback notes"
python pipeline.py projects/rivers package
python pipeline.py projects/rivers restore projects/rivers/checkpoints/000002.json
```

These are independent command examples. Restore rolls back project content as a new revision. See CHANGE_MANAGEMENT.md before using it. Follow PIPELINE_WORKFLOW.md for prerequisites. The package contains user-authored metadata, settings and timed captions. Nothing is uploaded.

## External jobs

Edit copies of image-request.json or video-request.json to match the profile, requested provider name and approved reference IDs. The manual adapter writes a local ticket. Optional --adapter NAME --fallback manual explicitly accepts a manual handoff when a named adapter is absent. It never orders media.

```powershell
python pipeline.py projects/rivers request image-request.json
python pipeline.py projects/rivers add generated result.png --ticket projects/rivers/requests/HASH.json --source "job record" --rights "pending"
python pipeline.py projects/rivers blender-brief intro sceneFile "Camera A, soft dawn, stone material, slow pan, packed textures, sRGB output"
```

Replace HASH with the actual request stem. Import a .blend as sceneFile first for the last command. Supply separately rendered clips via add. For Krita retain the .kra and import PNG layers. Switch engine names only after installing a compatible implementation in adapters.py. See MODULE_SPECIFICATIONS.md.

## Directory layout

project.json holds current data. assets contains immutable imports. backups and checkpoints preserve revisions. requests stores external briefs. cache contains prepared layers, clips, lists and hash sidecars. outputs contains masters. reports holds technical checks and rights exports. packages contains publishing data. errors.log appears on CLI failure. Keep private evidence separate from public packages.
