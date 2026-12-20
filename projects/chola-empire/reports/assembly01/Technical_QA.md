# Preliminary assembly 01 · Technical review

**Pass for preliminary playback** · Revision 24 · [Open MP4](../../outputs/CHOLA_PRELIMINARY_6348fb9c.mp4)

| Check | Result |
|---|---|
| Video | 1920 × 1080 square pixels · 16:9 · H.264 · 30 fps · 8,068 frames |
| Duration | 268.933333 s picture and 268.930612 s audio. The picture ends 2.72 ms after the last sample. |
| Narrative | 7 embedded chapter markers, 37 unchanged segment intervals and 63 exact shot spans. First frame 0, last frame 8,067. All video timestamps increment by 1/30 second. |
| Voice | Bitstream copied directly from the 44.1 kHz mono MP3. Both streams start at zero. 11,859,840 decoded samples match the original exactly. Peak -2.18 dBFS. Both breaths preserved. |
| Visuals | Approved illustrations · 1, 4.57 s. Fifteen reviewed maps, 66.50 s. Temporary cards · 47, 197.87 s. No other image inputs. |
| Maps | Original plate labels and timeline preserved. Moves stay within 2.1% magnification. Selected existing markers receive brief rings. All label boxes checked at both ends of the move. |
| Captions | 102 timed cues including the title. Same words and order as the locked speech. At most two lines. Maximum 19.83 characters per second. Internal phrase boundaries are editorial estimates. The separate SRT is for review, as captions are already visible in the picture. |
| Transitions | Incoming fades stay inside their own ten-frame windows. Chapter changes add no frames. The final eight frames dim to slate. |
| Decode | FFprobe, full FFmpeg decode and pipeline media.qa passed. No detected black intervals, missing streams or clipping. All frames were checked for signal. |
| Picture comparison | 138 decoded frames across every shot and caption cue compared with the planned screen composition at 480 × 270. Maximum mean RGB error 2.14 out of 255. |
| Change control | Locked inputs and decisions checked against the pre-assembly checkpoint. The silent clips remain cached independently. The video is a separate review derivative. |

[Shot ledger](Shot_inclusion.csv) · [Caption details](Caption_cues.csv) · [Map review](Map_QA.csv) · [Exclusions](Exclusions.md) · [FFprobe](ffprobe.json) · [Pipeline QA](pipeline_qa.json) · [Decoded samples](decoded_checks.csv)

**Review limits** · Frame inspection and technical decoding do not replace a human viewing of the complete film at normal speed. No final visual approval, asset clearance, gate decision or release package is implied.

MP4 SHA-256 `1fdbeb8cc182d6fbaa9694f69e9e8280bd9f599951fc2a74c88e3389c42de3db`
