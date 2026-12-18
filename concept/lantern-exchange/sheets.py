# Title, reading order, notes, production target, optional map pins
pages = [
("Architecture & landmarks", "LEFT TO RIGHT", [
("Stair houses","Stack narrow flats over shops. Alternate the stair side and vary the lit windows so neighboring homes feel occupied."),
("Exchange tower","Keep the ring above the roofs from Pip’s starting view. Its unbroken band of light points the way across the market."),
("Fan works","Frame the rotor between two heavy pipes. Spin the blades slowly behind the casing. Let steam drift away from the street.")
], ("SCALE STUDY","Start with a 3 m storey and a 1.2 m Pip. Test the tower silhouette before adding windows.")),
("Market stalls", "TOP ROW, THEN BOTTOM ROW", [
("Memory dealer","The merchant holds a single cube above the stock. Dim the trays when Pip approaches so the offered memory stands out."),
("Noodle counter","Three stools mark the public side. Send steam up the flue and leave the cook’s eyes visible under the hat."),
("Repair shop","Use the blue awning as a landmark. Give the work arm a slow reach, grip and return cycle."),
("Lantern maker","Show the craft in stages. Bare frames hang above rolls of paper, with finished lights facing the lane.")
], ("SHARED FRAME","Try a 4 × 2 m stall with a 0.8 m counter. Keep a clear space for Pip to approach.")),
("Street details", "TOP TO BOTTOM", [
("Lantern strings","Use one ribbed shell with three paper colors. Attach each lamp at its cap. Vary the swing slightly along the cable."),
("Steam & power","Match the pipe collars at both ends. Turn the elbow in quarter steps to route lines beneath the deck and up walls."),
("Street furniture","Light the rail posts along open edges. Keep benches and stacked crates in recesses. Catch the rain in little rings at the grate.")
], ("LIGHTING TEST","Give the paper a warm glow. Share one pool of light across a string so the shops stay brighter.")),
("Citizens & merchants", "LEFT TO RIGHT", [
("Pip","Keep the split scarf clear of the backpack. Its amber square should stay visible as Pip turns."),
("Noodle cook","Tilt the hat back to greet a regular."),
("Memory dealer","Hold the cube near Pip’s eye level. Let the hood follow the player."),
("Lantern helper","Lead with the ears. Let the lamp trail a step behind."),
("Boiler porter","Shift the weight before each step. The furnace brightens on the lift."),
("Mechanic","Aim the lens first, then turn the body and raise the wrench.")
], ("SILHOUETTE TEST","At street distance, check the scarf, hat, hood, ears, broad chest and single lens.")),
]
pages.extend([
("Modular construction kit","TOP TO BOTTOM",[
("Wall panels","Use a 2 m wide, 3 m tall frame. Swap the center for a solid panel, lit window, door or fan. Give the door and rotor their own pivots."),
("Deck & stair","Build a 2 × 2 m deck. Snap a rail or curb to any open edge. Use a 1 m rise for the stair to the fan works."),
("Stall assembly","Set two decks side by side. Add two wall panels, posts and awning. Slide the counter forward and leave room behind it for the vendor.")
], ("BLENDER SETUP","Use a 1 m grid. Place each origin at the lower left rear corner. Export one test bay to Three.js.")),
("First district map","WALKTHROUGH",[
("Arrival bridge","Start behind Pip. The dealer’s glowing cube draws the eye across the rail."),
("Memory dealer","Receive a memory of tomorrow. Pass right of the stall to reach the square."),
("Lantern maker","Match the cube’s pulse to a lantern. Follow its sound across the plaza."),
("Market square","Ask the cook or mechanic who left the recording. Keep the middle open."),
("Fan works","Climb the side stairs for a view of the market. Return by the same steps."),
("Exchange tower","Cross the narrow bridge. The ring answers with the same pulse.")
],("BLOCKOUT TARGET","Try a 40 m route with a 4 m clear lane. Check the camera at both bridge ends and beside the stalls."),[(.084,.943),(.26,.555),(.606,.563),(.467,.515),(.119,.187),(.893,.145)])
])

# Volume two continues the sheet numbers from the environment studies.
continuation = [
("The Memory Merchant", "LEFT, THEN RIGHT FROM TOP", [
("The offer", "The dealer lowers the cube to Pip’s eye level. Let it hover a finger’s width above the palm. Its light catches the underside of the hood."),
("Travel pack", "Two straps carry a rack of four memories. Keep the rack close to the back so the hem can swing clear when the dealer turns."),
("The missing memory", "One velvet pocket sits empty. Match its width to the cube in the dealer’s hand. Let Pip discover the connection as the lid opens.")
], ("LIGHTING TEST", "Dim the stock until the offered cube draws the eye from the far end of the bridge. Keep the dealer’s eyes visible.")),
("The Noodle Workshop", "LEFT, THEN RIGHT FROM TOP", [
("Hand mill", "The cook turns the crank. Two fluted rollers draw the dough down and cut it into strands. Let the ends curl as they reach the tray."),
("Taste test", "Lift a few noodles, pause, then tilt the hat toward Pip. Keep both eyes clear of the steam. The cook offers the first bowl of the night."),
("Basket and bowl", "Hang the basket by its long handle beside the pots. Repeat the red stripe on each bowl so the stack reads clearly from the street.")
], ("MOTION TEST", "Drive both rollers from the crank in opposite directions. When Pip recovers a memory, send one puff of steam up the flue.")),
("The Lantern Keeper", "FLIGHT, HELPER, ROOST", [
("Paper wings", "Four hinged frames unfold around a glowing belly. Light passes through the paper. Keep the brass ribs dark enough to read against it."),
("The invitation", "The helper raises a lamp. The moth dips its antennae to the glass, then the two lights pulse together. Give the helper time to look up."),
("Hidden in the string", "At rest the Keeper hooks onto a cable and folds its wings into a lantern. A slow blink gives it away before the wings open.")
], ("RIG TEST", "Fold the smaller wings first. Swing the larger pair over them like shutters. Check that the red tips clear the lantern at the base.")),
]

continuation.extend([
("The Sleeping City", "NEAR TO FAR", [
("The overlook", "Frame Pip beside a single lamp. Leave a strip of blue mist behind the red scarf. From here the player can trace the crossing before stepping onto it."),
("The crossing", "Carry the amber lights around the bend and up to the houses by the giant’s ear. Leave the taller bridges dark so the lower path stays clear."),
("The sleeper", "Two balconies form the brows. Run pipes from the chin into the street below. Let one window light up beside the ear when Pip sends a signal.")
], ("SCALE TEST", "Use one apartment window as the smallest unit. Keep the distant tower ring visible on the left as a landmark for the journey home.")),
("The Brass Door", "LEFT, THEN RIGHT FROM TOP", [
("Three memories", "Light one square beneath the fanlight for each memory Pip finds. When all three glow, let the arch pulse slowly enough to see from the bridge."),
("The release", "Turn the central gear. The smaller gears draw the bolts clear of the seam. Pause for a single heavy click before the doors begin to move."),
("The threshold", "Open both leaves toward the market. Let a wedge of blue light spread across the wet deck. The first lamps on the far bridge come into view.")
], ("ASSEMBLY TEST", "Keep the fanlight fixed. Set a pivot on each outer jamb. Leave room for both doors to swing past Pip without touching his scarf.")),
("The First Awakening", "TOP ROW, THEN BOTTOM ROW", [
("Rain   /   0–3 s", "Hold low on the empty lane. Pip sits against a pipe. A warm reflection trembles in the rain."),
("Contact   /   3–5 s", "Cut close. The Keeper touches Pip’s antenna. One spark and a soft chime break through the rain."),
("Reply   /   5–7 s", "Pip’s eyes light up. His head tilts toward the departing moth. The scarf lifts from the deck."),
("Arrival   /   7–10 s", "Cut to the bridge behind Pip. The dealer holds out a memory. Let the player take the first step.")
], ("CAMERA HANDOFF", "Match the final shot to the gameplay camera. Keep the rain continuous across the cut and let the market voices drift in.")),
])
