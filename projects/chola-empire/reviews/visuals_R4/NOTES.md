# Chola Empire · R4 review

[Use the new prompts](PROMPTS.html) · [Watch the 15 maps](Maps_R4b.mp4) · [Watch with the full narration](Film_R4b.mp4) · [Map times](Map_index.csv) · [QGIS working copy](../../production/geo/R4/Chola_Atlas_R4b.qgz)

Use the **R4b** video files for review. The earlier R4 renders are intermediate checks. The map sequence is silent, with the narration text visible. The full-length film includes the locked audio. Nothing has been promoted to the production registry.

## Illustration review

The [Magadha prompts](<../../../../../The Rise of Magadha Why Did One Kingdom Win/project files/Nano_Banana_Image_Generation_Prompts.md>) combine fine line, layered colour and an immediate sense of scale. [Indus Batch 1](../../../indus-valley/production/BATCH_1_PROMPTS.md) and [Batch 2](../../../indus-valley/production/BATCH_2_PROMPTS.md) lead with the subject and specify the watercolour and gouache finish. R4 uses their common technique with natural proportions and a 16:9 canvas. The prompt page links the actual earlier paintings. They stay in the owner’s existing project folders. No image was uploaded.

| First shots | What to compare |
|---|---|
| CH017 · Takkolam | Open Magadha Shot 13. Read the separate weights of elephant, cavalry and infantry in an elevated view. [Dynasties of India](https://www.ageofempires.com/games/aoeiide/dynasties-of-india) is a visual reference for the distinction between troop types. Keep the figures original and treat equipment, posture and grouping as illustrative. The composition does not assert the actual tactics at Takkolam. |
| CH013 · Thanjavur | Open Magadha Shot 15. Carry over the layered neighbourhoods, light and crowds. Replace the inland hill basin and fortification with a flat Tamil delta. Indus STREET, FIELD and VILLAGE guide the smaller settlements. |
| CH031 · The fleet | Use Magadha Shot 10 for water and depth. [The Viking Ship Museum](https://www.vikingeskibsmuseet.dk/en/news/viking-age-longships) informed the feeling of crew, sail and speed. Avoid borrowing the ship design. The [Chola naval account](https://www.cambridge.org/core/books/abs/nagapattinam-to-suvarnadwipa/naval-expeditions-of-the-cholas-in-the-context-of-asian-history/0D28FFD296A5575E375ACB928E294977) supports a fleet without fixing these hulls or sail plans. |
| CH003 · The court | Use the paint handling of Magadha Shot 15. Check that the command is readable at small size, the king has a real throne and the minister and secretary have distinct reactions. The [palace remains](https://www.tnarch.gov.in/gangaikondacholapuram) inform materials. The furnishing and faces are reconstructions. |

Retain the historical checks in [the research notes](../visuals_R3/RESEARCH.md). CH030 proposes a lively reconstruction of the new capital. Its streets and skyline are interpretive. CH043 and its two details need the same [museum reference](https://www.metmuseum.org/art/collection/search/39328). Only supply images you may use as references. Keep the unmodified downloads. There are 47 pending illustrations. The original CH001 stays in the opening.

## Reading the animation

The [Wikimedia historical map](https://commons.wikimedia.org/wiki/File:Chola_Empire_map_corrected-01.svg) distinguishes territorial categories by colour. R4 makes that distinction in successive frames. It does not trace a maximal border from the example. The [INFLIBNET overview](https://ebooks.inflibnet.ac.in/icp01/chapter/the-cholas/) identifies historical regions and the contest over Vengi. The [existing research](../../development/HISTORICAL_CHECKS.md) governs uncertainty. Each coloured patch is a hand-drawn regional approximation on the [existing atlas geography](../../production/geo/SOURCES.md). Neither the paths nor the changes at intermediate frames establish an exact boundary, battle location, itinerary or date of transfer.

- CH002 through CH018 move from the river setting into a Thanjavur base, northern expansion, the southern advance and the reversal at Takkolam.
- CH022 and CH035 distinguish mainland reach from fluctuating northern occupation in Sri Lanka. The composite spans different reigns. There is no island-wide sovereignty claim.
- CH029 follows the campaign to the lower Ganges. CH032 shows ships, a schematic path and selected ports’ broader sphere on Sumatra and the Malay Peninsula. No annexation is implied. CH036 is a separate trade connection including Barus in 1088.
- CH046 contrasts the Western Chalukyas and the Cholas over Vengi. CH050 and CH051 illustrate changing control and recovery, then CH053 and CH059 depict the Pandya advance and the end of imperial authority. The final wash is a historical simplification of a multi-party transition.

## Working files and checks

The connected QGIS session produced a separate 28-layer project, checked for valid layers, with 80 land-clipped polygon features, including repeated regions over time, and 12 schematic paths. It opens on CH035. To compare a different shot, filter both R4 vector layers by its shot field and display the matching background. Use 035 for the peninsula, or 029, 032, 036, 046 and 051 for their own views. Complete group changes and masks are drawn by [motion.py](../../production/geo/R4/motion.py) against the original QGIS-exported land, rivers and relief. QGIS shows the editable regions and routes. Animation is assembled with Python and FFmpeg. The shapes need historical review before any final use.

[Technical checks](QA_R4b.json) · [Illustration list](QUEUE.csv) · [Prompts as text](ALL_PROMPTS.md)

The full review has 8,068 frames at 30 fps, seven chapter markers, identical decoded narration and the unchanged 48 non-map clips. The silent reel has 1,995 frames. Both files have contiguous packet times. Sample comparisons detected motion across all 15 maps. The prompt page was checked for script syntax, 47 shot bindings and reference file existence. Interactive browser playback was not tested. The original atlas, earlier prompts and assembly remain intact.
