# Build notes — snowman-beach (authored, batch24)

Gate (verbatim from requirements/all-unique): `/output/entry.png` is a
whole PNG or JPEG, at most 1 MiB (1,048,576 bytes) and 1024 by 1024
pixels. entryFeeUsd: null (re-verified in sweep file + live GET).
Judge: on-subject first, joke at a glance, charm of face/pose, craft.

Concept candidates:
1. Snowman lifeguard blowing a whistle, melting in the chair. (discarded first)
2. Snowman ice-cream seller, tiny parasol, melt puddle, crab customer. CHOSEN —
   canonical archetype (seller pretending not to melt) with the joke in props:
   tiny parasol vs huge smug sun, sagging spheres, drips, puddle, brave wink.
3. Snowman surfer riding a wave that is washing him away.
4. Snowman building a sandcastle shaped like himself.
5. Snowman sunbathing on a towel, half puddle, sunglasses sliding off.
6. Snowman selling sunscreen from a cooler.
7. Snowman beach-volleyball player spiking his own head.

Delivery audit (Lessons 40/41): main.py writes ONLY
$OUTPUT_DIR/entry.png (default /output), stdlib only, gate asserted in
program (1024x1024, size <= 1,048,576), main wrapped so partial failure
still writes a valid image. No print-only delivery, no repo-local path.
Preview rendered and eyeballed: joke reads at thumbnail size; apron
tapered and puddle enlarged after first render.
Title (deliberate): First Shift, Still Smiling: A Snowman Sells Ice Cream
