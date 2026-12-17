# The Lantern Exchange · Modular kit 01

Open **Lantern-Exchange.blend** in Blender 5.2. Scene 01 shows the kit. Scene 02 assembles the same meshes into a short market approach. The render cameras, floor and studio lights live in separate collections. Press F12 to match the supplied stills. Use Shift+Alt+Z or the Overlays button to toggle overlays if needed.

## Placement

One Blender unit is one metre. All ten asset collections have placement offsets. Use the Asset Browser’s Current File library or append collections from the file. The two loose rail parts are excluded from the display view layer to avoid showing duplicates. The railing and curb have separate display decks under them.

| GLB | Placement in Blender |
| --- | --- |
| Deck | Rear left corner at walking height. Extends 2 m along +X and 2 m along −Y. Ignore small raised brass plates for collision. |
| Railing | Two lamp posts inset on a 2 m deck edge. Place at the same origin as Deck. |
| Post, Span | Use for a continuous run. Place a post at each 2 m mark and a span at the start of each interval. Its two beams meet the post faces. |
| Curb | Low 2 m stop along the back of a tile. Rotate around Z for other edges. |
| Stair | 2 m wide, 2 m deep, rises 1 m toward +Y. Origin below the high edge at lower floor height. |
| Wall_Solid, Wall_Window, Wall_Door, Wall_Fan | 2 m bays, 3 m tall. Base at rear left, face toward −Y. Align with the rear deck edge. |

## Three.js

Load **glb/Market_Street.glb** for the test layout, or load the individual GLBs and clone modules. Exports are Y-up. Blender +X stays +X, −Y becomes +Z. The packed 512 px atlas uses nearest filtering. Add environmental lighting and warm lights for the lamps. Studio effects and reflections in the renders depend on lighting and are not baked into the GLBs.

The door leaf pivots around local Y in glTF and the rotor around local Z. Look for LE_Door_Hinge and LE_Fan_Rotor in the individual files. In Blender use local Z for the hinge and local Y for the rotor. The parts are static until animated. Use simple box and ramp colliders in the game.

## Source

The editable .blend is self-contained. For procedural regeneration, execute tools/build.py with its absolute __file__ in Blender, then call write(tmp/'source.blend') in the same namespace. The source file contains the two new scenes. Run tools/publish.py in background Blender on that source to regenerate the kit and previews. Run python3 kit/tools/verify.py to check the exports.
