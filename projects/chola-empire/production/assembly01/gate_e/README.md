# Rebuilding the approved Chola assembly

The project is at revision 133. The [visual ledger](../../../reviews/gate_e/Approval_ledger.md) governs this cut. The old assembly01 review is a separate archived review. Its refresh script targets the preliminary format.

From the Chola project root, run the following in PowerShell with the same Python and FFmpeg environment.

```powershell
python production/assembly01/gate_e/picture.py
if ($LASTEXITCODE -ne 0) { throw "Picture pass failed" }
python production/assembly01/gate_e/sound.py
if ($LASTEXITCODE -ne 0) { throw "Sound pass failed" }
python production/assembly01/gate_e/mux.py
if ($LASTEXITCODE -ne 0) { throw "Mux failed" }
python production/assembly01/gate_e/verify.py
if ($LASTEXITCODE -ne 0) { throw "Verification failed" }
```

- The picture pass uses the project’s assembly01, model and media modules. The existing FFmpeg encoder writes self-contained silent clips. The shot manifest, cache paths and hashes are in [picture.json](../../../cache/gate_e/picture.json). A missing clip or changed source signature triggers a rebuild of that clip. Shared renderer changes invalidate dependent clips. R6 clips are always copied from the lock-checked sources. Never rebuild the locked maps from the earlier static plates.
- For audio-only work, keep the verified picture manifest and rerun sound, mux and verify. For picture-only work retain the existing validated atmosphere stem. The final mux joins without re-encoding video and keeps the original MP3 stream intact. The English captions are burned into the picture. The separate SRT is for reuse.
- To reproduce the artwork decisions, consult the signed-off registry snapshot in checkpoints/000133.json. The one-time registration script approve.py is already complete. Do not rerun it as part of routine rendering. The underlying originals, earlier checkpoint, locked maps and preliminary assembly are preserved.
- The render manifest is in reports/gate_e/Master.json. Its hash-specific filename keeps prior exports separate. New program versions should be accompanied by a fresh review report and checkpoint. No external images, music or recordings are fetched.
