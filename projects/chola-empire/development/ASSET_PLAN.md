# D1 · Visual asset production plan

**Cinematic Painterly 2D Historical Documentary** · [Style lock](VISUAL_STYLE_GUIDE.md) · [Queue](ASSET_QUEUE.csv) · [Storyboard](STORYBOARD.md)

The 63 rows remain in shot order. Filter by batch to work in the order below. Asset IDs never change. Zero visual reuses. Reuse palette, form references and geographic base data only. The single existing voice track stays at unity from frame zero.

## Manual illustration workflow

1. Start with [CH001](../production/nano/prompts/CH001_ART001.txt). In Nano Banana attach [REF01](../production/references/REF01_scene.png) as the visual guide and paste the complete text file. Request one wide painting. Check the still for the quiet title area and gold river bend before continuing.
2. Preserve the original download under production/nano/originals/CH001_ART001_v01.png if PNG. Keep the true extension for another native format and update the destination in the queue. Preserve original bytes. Use v02 for an alternative. Never overwrite a candidate.
3. Batch 02 consists of ten subject-specific studies. Before generating, pair the style guide with a permitted visual reference for the actual object or site. The [source key](../research/BIBLIOGRAPHY.md) identifies evidence, without granting reproduction rights. For CH004 and CH025–027 verify Thanjavur’s sanctuary, base and relief separately. CH009 requires a surviving crest view. CH030 requires Maligaimedu and the local temple. CH042, CH043 and CH061 require the Met bronze. CH060 requires the present courtyard. Avoid copying a later tower into earlier scenes.
4. Batch 03 groups the remaining 37 paintings by chapter. Use each shot’s [individual text file](../production/nano/prompts/) or the [complete prompt book](../production/nano/NANO_BANANA_PROMPTS.md). Check equipment and clothing against period evidence. Keep unsupported particulars out of view. Never send both style screenshots for an illustration.

## QGIS workflow

Batch 04 holds [15 map briefs](../production/geo/QGIS_SPECIFICATIONS.md). Open [Chola Atlas D1](../production/geo/Chola_Atlas_D1.qgz) and choose the shot bookmark. It contains navigation boxes and seven empty layer groups. No map plates or historical boundary geometry have been produced.

Use REF02 for presentation only. Verify coordinates, names, historic course changes and gazetteer identity before plotting places. Use the cited research for historical interpretation and record the source and licence of each spatial dataset independently. Keep dated political evidence apart from military actions and merchant contacts. Save later stills to production/geo/plates/ using the queue names. Review CH032 against CH035 and CH036 before accepting any maritime plate.

## Tracking

The authoritative working tracker is development/ASSET_QUEUE.csv. Each row contains the exact brief path, target path, references, historical limits, version, receipt, acceptance, SHA-256, rights and notes. Update status from Prompt ready or Specification ready to Received, Needs revision or Reviewed as appropriate. Record original filename, provider/model, date, prompt revision and reference provenance in notes. For maps log data credits and project version. Keep acceptance separate from receipt. Record the reviewer and rights evidence before pipeline import and approval. No asset has been accepted here.

The Gate C archive preserves the previous specification. Its authoring scripts and edit snapshots are historical. Do not apply them to the new revision. Subsequent changes to visible bindings require renewed visual review.

## D2 · Production update

CH001 is accepted as the painting benchmark. Start the [remaining batches](../production/nano/batches/START.md) with CH003. Use the [live queue](ASSET_QUEUE.csv) for tracking. The initial D1 instructions above describe the preparation checkpoint. All fifteen plates now exist in the atlas. See [D2 review](../reviews/D2/REVIEW.md).

## B01 revision 2

The [revised palace prompts](../production/nano/batches/B01.md) supersede the earlier settings for these six shots. All six await generation. [Research and watermark guidance](../reviews/B01_R2/RESEARCH.md).
