# Pip · The Lantern Exchange

Open **Pip.html** in a WebGL 2 browser for an offline preview. Drag to orbit and press a clip name to switch. Listen and Interact repeat for inspection.

**Pip.blend** is the editable Blender 5.2 file. Select Pip_Rig in the Outliner and change the active action in the Action Editor. The muted NLA tracks store the actions. Enable overlays to see the bones in Pose Mode. The second collection holds the render studio.

**Pip.glb** contains a single 31-bone rig, five material groups, 5,304 triangles, a packed 256 px texture atlas and five clips. At rest the tip of the antenna stands about 1.2 m above the soles. With the default glTF orientation the robot faces −Z and the camera looks at its backpack from +Z. Position the character at floor height. The large scarf should stay outside the body collider.

| Clip | Seconds | Game use |
|---|---:|---|
| Idle | 2 | Standing, blink and scarf movement |
| Walk | 1 | In-place loop |
| Run | 0.667 | In-place loop |
| Listen | 2 | Crouch and tilt head toward a signal |
| Interact | 1.4 | Reach with right hand and return |

Use the controller to translate the model. Match the movement speed to the animation playback rate. Start at about 0.28 m/s for Walk or 0.95 m/s for Run at a playback rate of 1. The limbs are short. Tune cadence in the game and use the ground controller to handle slopes and stair contacts. In testing the run sole grazed the floor by about 2 mm at its lowest sample.

## Three.js

Serve Pip.glb with the game. With a scene and render loop already set up, the minimal playback code is

```js
import { AnimationMixer } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const pip = await new GLTFLoader().loadAsync('/Pip.glb');
scene.add(pip.scene);
const mixer = new AnimationMixer(pip.scene);
const actions = Object.fromEntries(pip.animations.map(clip => [clip.name, mixer.clipAction(clip)]));
actions.Idle.play();
// Each frame, call mixer.update(deltaSeconds).
// To switch, call actions.Walk.reset().play().crossFadeFrom(actions.Idle, 0.16, false).
```

The GLB contains emissive materials. For a changing signal adjust Pip_Signal.emissiveIntensity. The browser preview adds small light halos anchored to bones and warms the emission under its lights. See tools/view.js. The GLB does not contain postprocessing, scene lights or collision geometry.

## Source

The tools directory includes the Blender generator and publishing scripts and the unbundled viewer. In Blender run build.py with its absolute __file__ and call save() in that namespace. Publish from tmp/pip/Pip-source.blend using publish.py in background Blender. The viewer template takes an inline base64 GLB and a bundled copy of view.js using Three.js r187. The standalone preview includes the Three.js license.
