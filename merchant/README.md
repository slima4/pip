# The Memory Merchant

The hooded dealer from [sheet 07](../concept/lantern-exchange/sheets/07-memory-merchant.png). [Open the offline viewer](Merchant.html) in a WebGL 2 browser. Drag to turn, choose a clip, and use Cube to see the hand after collection.

![Merchant and Pip in a temporary stall test](preview/Stall.png)

## Asset

- **Merchant.blend** has a rigged character, a separate memory prop and a portrait studio. Select Merchant_Rig and choose an action in the Action Editor. Unhide overlays for the stick bones. The muted NLA strips preserve all three clips. Use the Base bone for floor alignment.
- **Merchant.glb** contains a 14-joint skin and an animated socket, 10,548 character triangles, a removable 588-triangle cube, six shared materials and one packed 512 × 256 pixel atlas. The preview lights and floor stay in Blender. In Three.js the model faces +Z, stands 2.17 m high at rest, and has its origin on the floor. Pip is 1.2 m to the antenna tip.
- The Ember-colored eyes use Merchant_Eyes. The four memories in the travel rack share Merchant_Memory with the hand prop. Hide the OfferedMemory node after collection to keep the back rack lit.

| Clip | Length | Trigger |
| --- | --- | --- |
| Idle | 4 s | Loop. The dealer tilts their hood, blinks and steadies the hovering cube. |
| Offer | 2 s | Play once as Pip approaches. The dealer lifts the palm and curls the fingertips. |
| Acknowledge | 1.4 s | Play once at collection, hide the cube and return to Idle after the nod. |

## Three.js handoff

The integration photo is a local fit test in a copy of the original market. The production game and the graphics branch are unchanged. Compare against the latest counter and camera before adopting these values.

1. Embed the GLB with the existing offline loader. Replace the old dealer geometry, eyes and flare in world.js. Keep the stall, stock and collision boundary. Remove the obsolete blink binding for that face, preserving other reactions. Set shadow flags on the new meshes as for Pip.
2. At the original right stall, keep the front lip at x = 0.955 m and the counter top at y = 0.934 m. For the test, the counter top ran to x = 1.565 m (center 1.26, depth 0.61). The lower counter ran from 1.12 to 1.58. This makes room for the robe. Stack the nearest stock about 0.87 m either side of the stall center. The lowest sleeve sample across all three animations cleared the top by 2.9 cm.
3. Keep the existing collectible as the quest object. Hide the GLB prop and use the Socket bone to position that collectible after both animation updates, before visual effects are positioned. Avoid adding the old vertical bob twice. Keep the original pickup radius and XZ target. Restore visibility on replay.

```js
// 'dealer' is the loaded GLTF. The market scene has an identity transform.
const merchant = dealer.scene;
merchant.rotation.y = -Math.PI / 2;
merchant.position.set(2.075, 0, 16.29);
scene.add(merchant);
merchant.getObjectByName('OfferedMemory').visible = false;
const socket = merchant.getObjectByName('Socket');
const mixer = new THREE.AnimationMixer(merchant);
const clips = Object.fromEntries(dealer.animations.map(a => [a.name, mixer.clipAction(a)]));
clips.Idle.play();
// Each frame, before updating the collectible particles
mixer.update(dt);
socket.getWorldPosition(city.cubes[0].position);
```

At rest the socket is at (0.75, 1.45, 15.95) in world space. Keep the diamond upright and offset it in **world space** by (0, 0.39, -0.31) from the socket at 75% of the original size. The original diamond passed in front of the hood. A child of the rotating cube needs the inverse cube rotation applied to this offset each frame. Check side approaches for occlusion.

## Rebuild

From the repository root, run `blender --background --factory-startup --python-exit-code 1 --python merchant/tools/build.py` with Blender 5.2. This regenerates the portrait renders, GLB and editable scene, replacing any manual edits to them. The generator expects an empty background session. Save manual edits separately. Run `python3 merchant/tools/viewer.py` with the game’s Three.js and esbuild dependencies installed to rebuild the viewer.
