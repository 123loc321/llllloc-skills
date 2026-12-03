# TESTS: llllloc:task-upscale

Must trigger:
1. "upscale this pic" with a pasted picture. Expect: copied to a folder, script run at 15 percent, crop check, file card.
2. "make this frame 4K" with a Mac path inside a project. Expect: output in the project's `1_VISUAL ASSET/From Comfy UI/Upscale/Z-Image/`.
3. "upscale this one at 25%". Expect: `--denoise 0.25` for that picture only, the reply warns that faces can drift.

Must not trigger:
4. "redo these in 4K" on marked Magnific nodes. Expect: `llllloc:tool-magnific` RULE 10, not this skill.

Old against new: run test 1 on `llllloc/4_Lessons/Programs/ComfyUI/Upscaler test 2026-11-14/00_input.png` and compare with `10_zimage-thinkmode_cloud-rebuild_denoise15_4K.png`.
