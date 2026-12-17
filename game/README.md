# Sleep Signal · The Lantern Exchange

Open **index.html** in a WebGL 2 browser. The file embeds Three.js, Pip, the market GLB and all other game code. It runs offline. Sound begins after a gesture.

## Play

Look for the three floating gold cubes with diamond markers. Get close to one and press **E** to recover it. Return all three to the arched door at the top of the stairs. Press **E** near the door to restore the signal, then press **E** again to replay.

| Control | Action |
| --- | --- |
| WASD | Move relative to the camera |
| Shift | Run |
| Drag or arrows | Look around |
| Scroll | Adjust camera distance |
| C or double-click | Center the camera behind Pip |
| E | Interact, or listen for a direction hint when out of reach |
| R | Restart |
| M | Toggle sound |

On a touchscreen, use the lower left stick and push to its edge to run. Drag the scene to look around. The square button interacts or gives a hint.

## Project

The prototype uses the animated character from pip/Pip.glb and the modular kit in kit/glb/Market_Street.glb. The night market continues along new deck tiles built from the same kit. Stalls, traders, pipes, cables, towers, rain and light effects are generated in src/world.js. Reflections use a low-resolution mirrored pass for the wet lower deck. The controller and follow camera live in src/game.js, with custom street boundaries in src/street.js. Sound is synthesized locally with Web Audio.

This is one playable market block. The skyline is scenery. Tall obstacles shorten the camera arm, which can create a steep angle in tight corners. The stair controller uses eased steps and in-place animation, so feet may slide or intersect a tread.

## Development

From this directory use npm install and npm run build to regenerate index.html with Node and esbuild. Keep the two GLBs in their relative locations. Run npm test for headless movement and collision checks. The already-built HTML needs no installation.
