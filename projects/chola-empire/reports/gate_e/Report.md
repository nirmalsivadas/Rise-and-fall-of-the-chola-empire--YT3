# The Chola Empire · Gate E render and QA

**Passed technical QA** · [Play documentary](../../outputs/The_Chola_Empire_0c449b6b.mp4) · [English subtitles](../../reviews/gate_e/Chola_English.srt) · [Approval ledger](../../reviews/gate_e/Approval_ledger.md)

## Delivery

| Check | Result |
|---|---|
| Picture | H.264 · 1920 × 1080 · 16:9 square pixels · BT.709 · 30 fps · 8,068 frames · 268.933333 s |
| File | 211,132,756 bytes · SHA-256 `0eb5eba9ae1c4dcc29cd28b6d15d26fdf88400c48c940e9d686c8e742b70c840` |
| Default audio | English stereo AAC, 44.1 kHz. Voice at unity gain with original synthetic water, air, resonant tones, bronze, stone and low percussion. The ambience averages 27 dB below the voice. Sample peak −2.14 dBFS |
| Alternate audio | Original English mono ElevenLabs MP3 copied losslessly. Both compressed audio payload and decoded samples matched the supplied track exactly |
| Synchronization | Both tracks start at 0 and contain 11,859,840 samples. Audio ends at 268.930612 s. Picture ends 2.72 ms later as dictated by the original frame count |
| Text | 102 timed cues, including the opening title. Visible English subtitles and an SRT sidecar matching the preliminary assembly. Chapter names and all seven embedded start and end positions verified |
| Source lock | Original 37 segment intervals, narration wording, script, shot order, storyboard and audio binding preserved against revision 24. 48 original illustrations, 15 map source plates and 15 approved R6 clip checksums verified |
| Editing | 63 consecutive shots, 62 joins. Screen movement uses the existing still and push assignments, gentle directional pans, water highlights and timed titles. Chapter fades and clean cuts stay inside the approved spans |
| Validation | 8,068 decoded frames. Every picture payload matched its intended shot clip. Continuous timestamps, no missing frames, black intervals or clipping. All 1,995 map video frames matched R6 |
| Cue and transition checks | Compared 342 distinct decoded frames at the first, middle and last frames of every cue and shot to the intended composition at 480 × 270. Maximum mean RGB difference was 2.921/255 overall and 2.728/255 in the caption region |
| Listening and visual inspection | Inspected a decoded frame from every shot and listened to samples from the opening, battle, fleet and closing. Full-length signal, audio segment, subtitle and boundary checks were automated |

## Production notes

- CH013 was supplied at 864 × 1152. A widescreen window moves from the city gates toward the rooftops. This crops the portrait in the video without distortion. Its source file is preserved. Other illustrations were supplied at 1344 × 756 and scaled for the 1080p presentation.
- Existing paper edges, variations in painting style and visible corner marks remain in the owner-approved art. The generated lettering on CH006, CH040 and CH061 is illustrative and should not be used as a transcription. CH034 shows merchants and CH045 shows a council, following the approved files. The [CH054 qualification](../../reviews/gate_e/Approval_ledger.md) remains in effect.
- The first assembly export had a one-sample rounding difference on the AAC track. The delivery uses a 4,410,000-unit container timescale. The revised file passed the complete checks. The first export is archived in the project cache.
- No visual review remains. Before public distribution, the separate pipeline release records still need earlier gate decisions and rights verification. This production did not publish anything.

## Inspection files

[Shots 1–21](../../reviews/gate_e/Shots_1.jpg) · [Shots 22–42](../../reviews/gate_e/Shots_2.jpg) · [Shots 43–63](../../reviews/gate_e/Shots_3.jpg)

[Technical checks](QA.json) · [Pipeline checks](Pipeline_QA.json) · [Container metadata](Probe.json) · [Registration](Registration.json) · [Shot sources](Shot_ledger.csv) · [Transitions](Boundaries.csv) · [Screen samples](Screen_checks.csv) · [Caption wording](Subtitle_cues.csv) · [Audio segments](Audio_segments.csv) · [Sound design](Sound_cues.csv) · [Rebuild instructions](../../production/assembly01/gate_e/README.md)
