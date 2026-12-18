# The Memory Stall

The red canopy and rabbit helper follow sheet 02. The two travel cases follow sheet 07. The larger one has five memories and an empty pocket for the dealer’s offer.

- Open [the standalone viewer](Memory-Stall.html) locally. Drag to turn, scroll to zoom, or choose a detail view. Close and reopen the lids. Toggle Pip to judge the counter height. The viewer drives the hinges and hanging objects.
- [Memory-Stall.blend](Memory-Stall.blend) contains the editable stall and a packed copy of the rigged merchant for fitting. The portrait studio is separate. Select CaseWestLid or CaseEastLid to rotate it about its local X axis. The larger case opens to −17° and the smaller to −11°. Both close at 90°.
- [Memory-Stall.glb](Memory-Stall.glb) exports the stall, helper, display stock and pivot nodes. Load the merchant separately from the merchant folder. This keeps the quest cube, dealer animations and studio lighting independent of the shop. The stall has 19 mesh nodes, 33,536 triangles, 57 material primitives, seven materials and one packed 512 × 512 nearest-filtered atlas.

## Placement in the original market

The asset faces +Z in Three.js. Its deck surface is at local y = 0 and its runner reaches 0.934 m. Use these root transforms for the right stall. The dealer is a sibling of the stall.

```js
shop.rotation.y = dealer.rotation.y = -Math.PI / 2;
shop.position.set(2.075, 0, 16.05);
dealer.position.set(2.075, 0, 16.29);
scene.add(shop, dealer);
```

Replace the existing procedural shopfront, stock, helper, lamps and dealer. Preserve the upper buildings, camera boundaries, collision footprint and quest state. Check for floor overlap where the stall meets the street, hiding Deck if the street already covers the whole footprint. The first memory’s original XZ target is unchanged. Use the merchant’s Socket for the active collectible and hide the duplicate OfferedMemory prop. The small stamped cubes on the shelves and in the velvet cases are decoration.

For the counter, keep the open area in front of the dealer free. CaseWestLid and CaseEastLid each carry open_degrees and closed_degrees in userData. Set rotation.x in radians. The hanging pivots are LampWest, LampEast and Charm1 through Charm5. The viewer sways these about local Z. Keep the hanging key, chimes and pendants above the lid swing. Target the MS_Stock material separately from MS_Paper when adjusting exposure.

## Rebuild and verify

From the repository root with Blender 5.2 and the existing merchant asset, run the following in a fresh background session. The build regenerates the Blender file, GLB and three studio previews. Save manual edits separately before rebuilding.

```sh
blender -b --factory-startup --python-exit-code 1 --python stall/tools/build.py
blender -b stall/Memory-Stall.blend --python-exit-code 1 --python stall/tools/check_fit.py
python3 stall/tools/viewer.py
```

The viewer build uses the game’s installed Three.js and esbuild and the two character GLBs from the repository. The finished viewer works offline on its own. The fit check samples each animation frame against the open stall, then sweeps each lid at one-degree intervals against the stock and surrounding stall parts.
