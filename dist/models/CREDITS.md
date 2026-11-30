# Tabby House Cat

Source: https://mint.gg/free-3d-models/tabby-house-cat
Author/publisher: Mint (model generated with Mint Modeler, as disclosed by publisher).
License: CC0 1.0 Universal, as stated on the publisher page.
License URL: https://creativecommons.org/publicdomain/zero/1.0/
Original GLB: https://cdn.mint.gg/owned-artifacts/9b6a2e86f9d910cacf78fcaca0efe351dd4360f906d09073f16abc14bf60bc3d
Downloaded: 2026-11-30.
Modifications: runtime scale, origin/placement, orientation, material roughness and metalness. Breathing motion applies to the parent transform. The source is a static seated mesh with no skeletal animation. Only one courtyard resident is replaced for appearance comparison; walking animation has not been added to this model.

## Refined seated version

`tabby-house-cat-refined.glb` derives from the CC0 source. The body/back albedo atlas was edited with image generation to add coherent tabby markings while retaining the existing UV layout. The low curled tail/contact region was shortened in depth with a continuous deformation, preserving mesh topology. Eight morph targets and a 12-second seated idle loop were authored in Blender: breathing, left/right head look, soft nod, left/right tail motion and left/right ear flick. No standing or walking cycle has been made. `tools/refine_cat.py` and the packed Blender authoring scene reproduce these changes.

## Chestnut / 栗子 — standing and walking orange-and-white cat

Original asset: "Orange Tabby" by vinish.dev.
Source: https://vinish.dev/free-3d-models/cats
Original file: https://vinish-models.pages.dev/cats/orange-tabby.glb
License: Creative Commons Attribution 4.0 International.
License link: https://creativecommons.org/licenses/by/4.0/

Modifications for Cat Online: recoloured the existing vertex-colour coat with a white bib, belly and socks; slightly reduced eye geometry and adjusted the silhouette. Retained the source's 32-joint quadruped skeleton and Idle, Walk, Trot, Run, Sit and Meow clips. Published as `chestnut-rigged-cat.glb`. Credit and license link are also included in the site's About screen. This asset was adapted from the credited source and was not modelled from scratch.

The original GLB and packed editable Blender scene are under `source-assets/`; `tools/build_walking_cat.py` reproduces the changes. Walking and third-person movement are integrated separately in the website, with animation cross-fades and a speed-dependent playback rate.

## New round-faced orange-and-white static study

`round-cat-static.glb` is newly authored geometry for this review, made with `tools/build_round_cat.py`. It does not reuse any earlier cat mesh or rig. Organic body geometry is fused and smoothed; recessed eye openings, almond eye surfaces, pinnae, muzzle, paw and whisker details are modelled separately. The coat is authored in object space and baked to PBR colour/normal maps. No purchased character, external cat texture or generated concept image is included in this asset.

The model remains static on purpose for the agreed appearance-review stage. It has no skin or animation. The packed Blender authoring scene and source coat/normal maps are under `source-assets/`; the actual GLB is used by both the standalone review viewer and the courtyard review mode. Hero/front/side/back images are offline renders of this same geometry.
