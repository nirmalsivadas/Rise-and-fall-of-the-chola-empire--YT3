# Chola preliminary assembly

[Watch the cut](../../reviews/assembly01/Review.html) · [Unfilled shots](../../reports/assembly01/Missing_illustrations.md) · [Technical review](../../reports/assembly01/Technical_QA.md)

This workflow produces a review copy only. It reads the existing pipeline model and uses its shot spans, media cache, QA, FFmpeg and FFprobe. Revision 24 and `checkpoints/before-preliminary-r24.zip` provide the original baseline. There are no changes to the release renderer or formal approvals.

## Replacing one card

1. Identify the shot from the missing list and check its subject, historical qualifications and expected filename. Match the actual art to the scene before recording anything. Keep all six B01 R2 briefs frozen until the owner requests revision. CH003, CH020, CH023, CH028, CH048 and CH057 need a new review of facial expression, individual people, royal stature, the action of giving an order, the hierarchy of the ministers and believable palace scale. Never use a feedback screenshot as a production file.
2. Inspect the owner-supplied original using the first command below. Use the actual ID and file. The check covers the manifest binding, filename conflicts, decode, extension, 16:9, orientation, transparency, one frame and SHA-256. It flags undersized art. Inspect for marks, anatomical errors, costume, material detail, focal placement and enough clear space for subtitles and overlays. Resolve defects before approval.
3. For an identified delivery, register the same file with the second command. This stores the original bytes in a new version, uses the pipeline's content-addressed asset store, records provenance, keeps rights unresolved, and updates the queue. A draft stays off screen. Inspect the resulting file and hash with the owner. Never replace approved originals. If a queue update was interrupted, use the sync command after verifying the registry.
4. Only after explicit approval of that exact file, record the decision through the existing pipeline’s asset acceptance command and sync its queue entry. Document the user decision and version in the production log. This grants no publishing rights or gate approvals.
5. Refresh the review. Each silent clip has a separate key. A single approved replacement changes only its own clip, and the streams are joined again without re-encoding unchanged shots or narration. Refresh archives earlier review files, checks the video and regenerates reports. Verify the changed keys, watch the cut around the join and check caption contrast over the painting. A title or styling code change can legitimately affect multiple keys.

Run from the Chola project folder in normal Python mode. CH004 is an example only. No replacement has been supplied in this assembly.

```powershell
python production/assembly01/receive.py CH004 "C:\path\to\CH004_ART004_v01.png"
python production/assembly01/receive.py CH004 "C:\path\to\CH004_ART004_v01.png" --register
```

After the owner approves the exact registered version, the asset step is separate.

```powershell
python ../../pipeline.py . accept ART004
python production/assembly01/receive.py CH004 --sync
```

Rebuild the preliminary cut and run technical checks.

```powershell
python production/assembly01/refresh.py
```

Use `python production/assembly01/refresh.py --check` to check the current review data and video hash without changing files. The original 63-clip cache was confirmed on an unchanged rebuild. A single source change was also checked in memory. No draft was accepted to exercise this path.

## Review limits

The movie contains visible captions. The separate SRT is for independent review. Phrase breaks inside timed shots are estimates. The index stores existing prompt text for manual reference only. A shot button seeks a short distance into the shot to show the stable frame. Direct MP4 playback works independently of the review index. Full visual approval and rights clearance are pending.

## Approved map lock

The user approved all fifteen R6 animations. Future illustration refreshes copy the exact captioned clips listed in [MAP_LOCK.json](../geo/R6/locked/MAP_LOCK.json) after checking file digests, IDs and shot spans. The older D2 stills and prior review exports retain their original states. Use the [first illustration delivery](../../reviews/illustrations_01/Review.html) for the current intake.
