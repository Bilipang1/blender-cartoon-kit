"""THE SEASON PRESETS of the world kit (step 5, user 2026-12-04: "need different season presets as well"): ONE table every
terrain piece reads, picked per scene like the light presets (spring / summer / autumn / winter x any of the 6 presets).
Each piece adds the keys it uses when it is built and measured (leaves: trees, fields: fields, ice: water ...): no
key here is a guess for a piece that does not exist yet.

Colours are INPUT colours, pre-compensated for AgX Medium High Contrast (it crushed blue: #7ba23d in came out #5f711d)
and MEASURED out against the refs (assets/terrain/ref/):
  summer = Czech 0-10 s, 20-22 s: grass shade #689032 / mid #7ba23d / lit #8db344
  autumn = Czech 25-40 s, 57 s: the grass stays green (#6a7e3b at 33 s), dry patches, orange / yellow / green trees
  winter = Sniper 28-60 s: lit snow warm cream #dcd4c7 / #dfd6c9 (never pure white), snow in shade blue #5c708f-#6079a1,
           smooth soft drifts, trodden trails a blue dent, clean (no grass through it but a few dry stalks)
  spring = NO REF in the folder: real-world knowledge in the house style (fresh paler yellow-green, wet darker earth,
           daisies / dandelions / speedwell)
GROUND keys (field_ground): grass / pale / deep / big = the field's 4 area tones, speck = the leafy fleck, speck_k = its
size, grain = the painted texture's value range (snow is smooth), dirt / dirt_dk = worn ground, blades = parts.meadow
kind of the tufts, tuft_k = tuft density, flowers + fl = wildflower colours + amount, self = the self-lit share of the
ground (grass 0.35: low suns keep it green; snow 0.8: its shade stays pale blue-grey like the ref's, never navy), gain = the
ground's emission strength (snow 1.2: an input colour cannot pass white), bump = the crust's grain (snow), rel = the
relief tone ramps (lit r0-r1, far side d0-d1; snow wide = a soft gradient), drift = snow drift height (m),
cool = (blue, k): darker snow re-hued to that blue at the same brightness (falloff, shadows, drift far sides).
FOREST keys (piece 2, relief.forest(); trees = input colours of the drawn crowns, (lit, shade) per tree, measured on the
world-haze diagnostic grabs vs the refs: autumn Train 23.5 near, summer Czech 3, winter Sniper 44, spring knowledge):
kinds = weights (round broadleaf, oval broadleaf, conifer, bare sapling), crowns = [(lit, shade)] (repeats = weight),
conifer = (lit, shade) of the needles, snow_on + snow = (lit, shade) of snow on the tiers, trunk = (lit, shade),
canopy = (gap, crown tones...) of the painted canopy on the ground where the forest is dense / far, lone = share of
candidates that stand as single trees on the open ground (default 0.004), edge_w = metres up the slope over which the
forest thins out (default 5; winter 14: Sniper 44's scattered pines in front, denser up the slope)."""

SEASONS = dict(
    spring=dict(grass="#a6e83a", pale="#b6f04a", deep="#8cd03c", big="#9ee238", speck="#78bc3a", speck_k=1.0, grain=(0.9, 1.08), self=0.35,
                dirt="#7c6a52", dirt_dk="#5e4e3c",                      # wet dark earth (thaw, rain)
                blades="green", tuft_k=0.8, flowers=("#f6f2e6", "#f6d23a", "#8aa8ec"), fl=3.0),      # daisy, dandelion, speedwell; v1 #a8e45c came out #a5c173 = a washed summer
    summer=dict(grass="#92da58", pale="#a6e464", deep="#7cbc4a", big="#8ace52", speck="#74aa44", speck_k=1.0, grain=(0.88, 1.1), self=0.35,      # r3: green lifted (#7a8e3d vs ref #7ba23d)
                dirt="#968c72", dirt_dk="#7c7058",
                blades="green", tuft_k=1.0, flowers=("#3d5fd6", "#d8352c", "#f2d244", "#f4f0e4"), fl=1.0),
    autumn=dict(grass="#98b45c", pale="#acbc66", deep="#84a050", big="#90ac56", speck="#788e48", speck_k=1.0, grain=(0.88, 1.1), self=0.35,      # r3: ref 33 s grass stays green (#6a7e3b); v1 read khaki
                dirt="#968a6c", dirt_dk="#7c6e54",
                blades="dry", tuft_k=1.0, flowers=("#f2d244", "#f4f0e4"), fl=0.4),
    winter=dict(grass="#fbf3e6", pale="#fff8ec", deep="#a8b8dc", big="#f8f0e2", speck="#8a7650", speck_k=0.4, grain=(0.97, 1.03), self=0.45, gain=1.25, bump=0.4, rel=(1.0, 1.3, 0.55, 0.98), drift=0.22, cool=("#8ea8dc", 0.85),      # user "Theirs still look better (snow)": granular crust (bump), soft drifts, blue gradient on their far sides, crisper shadows (self 0.8 washed them out)
                     # warm cream snow, slopes from the sun BLUE (ref drifts #5c708f-#6079a1); v1 #e8eaf0 came out neutral grey #c8c9cb (ref #dcd4c7)
                dirt="#c4c8d6", dirt_dk="#aeb4c6",                      # trodden snow: a blue-grey dent (v1 grey-brown read as holes)
                blades="dry", tuft_k=0.06, flowers=(), fl=0.0),      # a few stalks: 0.25 read as a dirty field (the ref snow is clean)
)

# piece 2 FOREST keys (NEW keys only: the piece-1 values above stay as measured)
_RED, _ORA, _YEL, _OLV = ("#bc5048", "#7e3c3e"), ("#d07a3c", "#7c4c34"), ("#cca23e", "#665a40"), ("#8a9a52", "#4e5a3a")      # measured r2 (clear) red #c85341 / orange #d27c3b / yellow #cba14c: a step over the overcast ref
SEASONS["spring"].update(kinds=(0.5, 0.2, 0.3, 0.0), crowns=[("#b8e266", "#5c8c38")] * 3 + [("#a4d856", "#4e8232")] * 2 + [("#c8e87a", "#6a9440"), ("#f6f0f2", "#b4a6b8")],      # knowledge: fresh light greens + a little blossom white
                         conifer=("#3e6a4a", "#1c3628"), trunk=("#4e443c", "#2a2420"), canopy=("#3a6234", "#8cc050", "#a0d058", "#78b048"))
SEASONS["summer"].update(kinds=(0.5, 0.2, 0.3, 0.0), crowns=[("#80c050", "#4c7c4a"), ("#70b44c", "#447246"), ("#8cc858", "#54824a"), ("#62a84e", "#3e6c44")],      # Czech 3: lit #88ae58-#89b150, shade #3f5f3a-#213c2b
                         conifer=("#3a6648", "#1a3428"), trunk=("#4e443c", "#2a2420"), canopy=("#2a4a2a", "#5a8a3a", "#4a7a34", "#6e9a40"))
SEASONS["autumn"].update(kinds=(0.5, 0.18, 0.32, 0.0), crowns=[_RED] * 3 + [_ORA] * 3 + [_YEL] * 3 + [_OLV],      # Train 23.5 near: red #a4534a, orange #bf753f, yellow #bb913b, olive #6f8052; conifers #2b3641-#384b55
                         conifer=("#3e5262", "#1e2c36"), trunk=("#4e443c", "#2a2420"), canopy=("#3a3a3a", "#a04a36", "#c0702e", "#b8902e", "#3e4e58"))
SEASONS["winter"].update(kinds=(0.0, 0.0, 0.93, 0.07), lone=0.03, edge_w=14.0, crowns=[("#7a6a5a", "#4a4038")], snow_on=True, snow=("#d8e2f6", "#4a66ac"),      # Sniper 44: pines heavy with snow, lit #b6c1cc-#d6e3ef, shade #60728c-#7889a2, a few bare saplings
                         conifer=("#2e4a3c", "#15281e"), trunk=("#5a4a40", "#2e2620"), canopy=("#5a6a84", "#e8ecf2", "#c4cede", "#a8b8d0"))


# piece 3 FAR RIDGES keys (NEW keys only; ridges.py): input colours of the FAR LAND before the air (each layer then steps
# toward the hour's air colour, so these carry a layer's hue, not its value): ridge = (land, second tone) of the land
# (the far layers are the land colour; the nearest layer's streaks mix in the second tone: forest shade, or the snow on a
# winter forest), ridge_pine = the pine streaks + tips, ridge_deep = the shade side (painted, from the real sun), ridge_snow =
# (snow, cap) snow above `cap` x the crest height on the mountains (winter needs none: its ridge colours ARE the snowy land).
# Measured on the world-haze diagnostic grabs vs Czech 0.5 / 3 / 5, Train 23.5 / 29, Sniper 44; spring = knowledge.
SEASONS["spring"].update(ridge=("#6a9a4e", "#3a6236"), ridge_pine="#22402e", ridge_deep="#3e5e7c", ridge_snow=("#f2f6fc", 0.72))      # knowledge: fresh greens, the high peaks still white
SEASONS["summer"].update(ridge=("#4e7e4c", "#2c5034"), ridge_pine="#1e3a2c", ridge_deep="#3a5a78")
SEASONS["autumn"].update(ridge=("#8a6446", "#4e3c34"), ridge_pine="#2a3640", ridge_deep="#4a5070")      # the far autumn forest averaged: rust / orange / olive + dark conifers
SEASONS["winter"].update(ridge=("#6c84ae", "#a6bade"), ridge_pine="#3a5080", ridge_deep="#6a88c8")      # the far SNOWY FOREST as seen far (Sniper 44: near forest mid #7c8da6 under lit snow #b9c6d4; far #7e9bc2 -> #85a2c8): the land a step UNDER the air, the nearest layer's second tone = the snow on it; pure snow #eef3fb (and #a8bce0, #8ea4cc) stepped DARKER toward the air and the layers merged (#99aac3 / #94a7c3)


# piece 4 ROAD + PATHS keys (NEW keys only; roads.py, and field_ground's worn spots draw with them): input colours,
# pre-compensated for AgX MHC + the presets' field, MEASURED on the stage / low grabs vs the refs (roads.py docstring):
# road = (lit, mid, shade) of the dust / gravel (patches; the gravel grain's bump spreads them like the ref's), path = the
# same for a trodden field path (a step browner, Czech 21), rut = (tone, k) of the wheel lanes (packed: a step darker,
# smoother), crown = (light, deep) of the grass crown + moss patches, pebble = [(lit, shade)] of the pebbles near the lens
# (drawn, toon), grit = the painted pebble specks far off, damp = (tone, k) wet patches, leaves = fallen leaf colours,
# puddles = how many puddles in the ruts (0-1), snow_road = winter only: (trodden, rut floor, rut lines, prints).
# Summer = Czech 0.5 / 3 / 20 (lit #dabb95, mid #c2a27f, shade #a38463, crown #93a651, pebbles #807357 / #594d35);
# autumn = Czech 28 / 30 / 33 / 38 (greyer, damp: mid #a0907a, lit #b1a289, shade #776a5f, moss #5b742d); winter =
# Sniper 32 (snow #d6cdc2 / #dfd6cb, track lines #7d8b96-#848c9f, prints blue-grey dents); spring = NO REF: knowledge
# (wet dark mud, puddles in the ruts reflecting the sky with a darker wet rim, fresh green crown).
SEASONS["summer"].update(road=("#ffd496", "#f0c084", "#d8a26a"), path=("#cca47c", "#b08a62", "#8e6e4c"), rut=("#d6aa7c", 0.5),
                         crown=("#a4c858", "#92b84e"), pebble=[("#7a6c50", "#3a3226"), ("#7e7666", "#3e3a32"), ("#665a44", "#2e2820")],
                         grit="#5a4c38", leaves=(), puddles=0.0)
SEASONS["autumn"].update(road=("#d2c6ac", "#bfb199", "#9c8e7c"), path=("#c2ae92", "#ae9a80", "#8c7a66"), rut=("#aa9c8a", 0.5),
                         crown=("#7e9a52", "#6a864a"), pebble=[("#6c685e", "#2c2a26"), ("#5e6a52", "#283024"), ("#7a7266", "#34302a")],
                         grit="#3e3a34", damp=("#8a7e70", 0.5), leaves=("#d47a34", "#d2a63a", "#b84a3c", "#8a5a30"), puddles=0.0)
SEASONS["winter"].update(road=("#fdf6ea", "#f4f0ea", "#d8deec"), path=("#e8eaf2", "#dadeea", "#c2cade"), rut=("#c8d0e2", 0.7),
                         crown=None, pebble=[], grit=None, leaves=(), puddles=0.0,
                         snow_road=("#e2e4ee", "#c6cee2", "#8c96ae", "#b2bccf"))      # trodden middle, rut floor, rut lines (Sniper 32: thin crisp blue-grey #7d8b96-#848c9f; #7282aa came out #96a9c5), footprint dents
SEASONS["spring"].update(road=("#9c8670", "#86705a", "#6a5644"), path=("#8e7a62", "#7a6650", "#5e4c3c"), rut=("#6a5644", 0.6),
                         crown=("#a8da54", "#8cc048"), pebble=[("#7a6e5e", "#3a3229"), ("#6c6a62", "#302e2a")],
                         grit="#3a3026", damp=("#5e4c3e", 0.55), leaves=(), puddles=1.0)
# piece 4 r6 (coordinator, Czech 28 / 38: dark wet patches in the autumn ruts, darkest 15 % #4a4754-#615859): wet = (tone, k)
SEASONS["autumn"].update(wet=("#545264", 1.0))      # #6a6272 came out blue-violet #646889, #56504c warm #594f46, #58505a #605450 (refs #4e4f5a-#615859)


# piece 5 GRASS + FLOWERS + TUFTS keys (NEW keys only; grass.py): the near blades are LIT like the ground (field_ground.
# light_out) and take their body colour from the ground's own patches at their spot, so these are the gradient AROUND it:
# blade = (root, tip, tip_k, body x) input colours (root dark, tip pale over the last ~40 %) + the linear multiplier on
# the ground's patch colour for the blade body, dry_blade = (colour, share) of yellowed clumps, mead = (field tufts,
# leafy rosettes, verge carpet, height) multipliers, stalks = (lit, shade, a m2) dry stalks / twig bushes (winter),
# floor = x the ground under the clumps' cover (the dark gaps), paint = (dark mark x, light speck colour, light share,
# amount) of the FAR paint, lush = (x, k) wet low ground deeper + lusher, lawn = x on the whole grass (spring: lawn_5's
# dull early-spring olive), leaf_k = fallen leaves on the grass (autumn; colours = `leaves`). Flowers reuse `flowers` +
# `fl` (piece 1's colours + amount). Measured in grass.py's docstring; spring grass = lawn_5, its flowers = knowledge.
SEASONS["summer"].update(blade=("#1e4418", "#d4ec74", 0.75, (0.8, 0.92, 0.62)), dry_blade=("#c4b46a", 0.03), mead=(1.0, 1.0, 1.0, 1.0), stalks=None, floor=(0.52, 0.6, 0.48),
                         paint=((0.34, 0.46, 0.32), "#c8e474", 0.35, 1.0), lush=((0.8, 0.9, 0.74), 1.0), leaf_k=0.0)      # linear
SEASONS["autumn"].update(blade=("#3a5a26", "#d2de5e", 0.6, (0.78, 0.95, 0.6)), dry_blade=("#c8aa5a", 0.06), mead=(0.2, 0.15, 1.0, 1.0), stalks=None, floor=(0.75, 0.78, 0.7),
                         paint=((0.42, 0.5, 0.38), "#cad064", 0.3, (0.35, 1.0, 1.0)), lush=((0.8, 0.9, 0.74), 1.0), leaf_k=1.0)      # linear
SEASONS["spring"].update(blade=("#2a5a1c", "#c8d06a", 0.8, (0.84, 0.95, 0.68)), lawn=(0.42, 0.4, 0.3), dry_blade=None, mead=(0.9, 1.2, 0.8, 0.8), stalks=None, floor=(0.54, 0.62, 0.5),
                         paint=((0.38, 0.5, 0.34), "#d6f282", 0.35, 1.0), lush=((0.72, 0.84, 0.68), 1.0), leaf_k=0.0)      # linear
SEASONS["winter"].update(blade=None, dry_blade=None, mead=(0.0, 0.0, 0.0, 1.0), stalks=("#9a8670", "#5e5044", 0.012),
                         paint=None, lush=None, leaf_k=0.0)


# piece 6 FIELDS keys (NEW keys only; fields.py): field_kinds = the patchwork's kinds + weights (fields.KINDS; pasture = a drawn
# meadow block), field = {kind: (dark, base, lit)} input colours of each kind's drawn tones
# (dark = the row / furrow / mown-stripe tone, base = the field's flat block, lit = the sheen / ridge / windrow / shoot
# tone), field_edge = the margin line between fields. Winter: every field lies under snow, (dark, base, lit) = (the rows /
# stalks showing through, snow, lit snow). Refs + measures in fields.py's docstring; spring = knowledge (no ref).
SEASONS["summer"].update(field_kinds=dict(crop=0.26, ripe=0.3, hay=0.16, plough=0.14, pasture=0.14), field_edge="#3e7a48",
                         field=dict(pasture=("#327a28", "#4e9e36", "#6ab446"), crop=("#245e30", "#3a8838", "#58a44a"), ripe=("#b07a18", "#d8a434", "#f0c858"), hay=("#849634", "#a8b83a", "#ccc458"), plough=("#5a3820", "#7e5028", "#9c6c3c")))
SEASONS["autumn"].update(field_kinds=dict(stubble=0.36, plough=0.34, crop=0.1, pasture=0.2), field_edge="#5e6e3c",
                         field=dict(pasture=("#7a7450", "#a09a6a", "#b8b07e"), stubble=("#a08850", "#ccb47a", "#e2d29a"), plough=("#4a3018", "#6e4a22", "#8a6638"), crop=("#4a7a34", "#6a9a44", "#88b45a")))
SEASONS["spring"].update(field_kinds=dict(plough=0.24, shoot=0.26, crop=0.2, rape=0.1, pasture=0.2), field_edge="#5e8e3c",
                         field=dict(pasture=("#5e8a2c", "#84aa40", "#9cbe52"), plough=("#483220", "#6a4c26", "#86643c"), shoot=("#483220", "#6a4e2a", "#86c444"), crop=("#5e4a34", "#9ccc48", "#bce070"), rape=("#b0a024", "#e8d030", "#f8e460")))
SEASONS["winter"].update(field_kinds=dict(plough=0.4, stubble=0.35, pasture=0.25), field_edge="#c4d0ea",
                         field=dict(pasture=("#c8d4ec", "#fbf3e6", "#fff8ec"), plough=("#a4b4d8", "#fbf3e6", "#fff8ec"), stubble=("#b0b6c4", "#fbf3e6", "#fff8ec")))      # the stubble rows a faint blue-grey through the snow (brown drew rows of sticks)
SEASONS["autumn"].update(field_speck=1.9)      # piece 6: x the fields' dark speckle (Train 21.4 meadows from above: LC 27 vs ours 12 at 1.0)


# piece 7 NEAR TREES keys (NEW keys only; trees.py): input colours of the drawn hero trees, (lit, shade) per crown,
# measured on the world-haze diagnostic grabs vs the refs (trees.py docstring): tree_crown = {kind: [(lit, shade), ...]}
# for the round / birch / poplar crowns (a tree picks one) and (lit, shade) for spruce / pine needles + "blossom" (spring);
# tree_far = {kind: (lit, shade)} the forest tone (piece 2's crowns / conifer) a crown eases to between trees.EASE m
# (conifers ease to `conifer`); tree_bark = {kind: (lit, shade, mark[, upper lit, upper shade])}; tree_bare = deciduous
# bare (winter); tree_twig = (lit, shade) of the fine twigs; tree_snow = (lit, shade, gain) of the snow pads on the
# spruce, caps on the pine clumps and the line on the big limbs (None = no snow); tree_pool = (colour, alpha) of the
# shade pool under a crown; tree_litter = {kind: colours} fallen leaves under it (autumn), tree_litter_k = amount,
# tree_petals = petal colours under a blossom tree (spring). Summer = Czech 12 / 22.6, autumn = Czech 31 / 38 + Train 34,
# winter = Sniper 27 / 46 / 56 + lawn 17.3, spring = lawn 5 + knowledge (blossom).
_BARK = dict(oak=("#7a6c5e", "#3c342c", "#2a221c"), lime=("#80766a", "#403a34", "#2c2824"), birch=("#f4f0e8", "#a6a8ba", "#1c1a1e"),
             poplar=("#8e8c80", "#4a4a46", "#2e2e2a"), spruce=("#6a5444", "#34281e", "#22180e"), pine=("#6e6052", "#382e26", "#241c16", "#d07a44", "#7a3c22"))
SEASONS["summer"].update(tree_crown=dict(oak=[("#6da667", "#517474"), ("#77ad67", "#547a77")], lime=[("#72b07a", "#547d6a")], birch=[("#a0d494", "#587a66")],
                                          poplar=[("#77c07a", "#4b8556")], spruce=("#5d7f6c", "#1e2d5a"), pine=("#5d7783", "#252f4e")),
                         tree_far=dict(oak=("#80c050", "#4c7c4a"), lime=("#70b44c", "#447246"), birch=("#8cc858", "#54824a"), poplar=("#70b44c", "#447246")),
                         tree_bark=_BARK, tree_bare=False, tree_twig=("#5a5248", "#2a2620"), tree_snow=None, tree_pool=("#1e3a1a", 0.6),
                         tree_litter={}, tree_litter_k=0.0)
SEASONS["autumn"].update(tree_crown=dict(oak=[("#ffbe62", "#9e4e1c"), ("#ffb45c", "#9a4a1a")], lime=[("#f6bc52", "#b0783e")], birch=[("#e8c04c", "#8a7038")],
                                          poplar=[("#d8c040", "#6e6232")], spruce=("#46705a", "#16283e"), pine=("#466a60", "#18283a")),
                         tree_far=dict(oak=("#d07a3c", "#7c4c34"), lime=("#cca23e", "#665a40"), birch=("#cca23e", "#665a40"), poplar=("#cca23e", "#665a40")),
                         tree_bark=_BARK, tree_bare=False, tree_twig=("#5a5248", "#2a2620"), tree_snow=None, tree_pool=("#34361c", 0.55),
                         tree_litter=dict(oak=("#b8703a", "#8a5a30", "#c48a40"), lime=("#d8a038", "#e0b840", "#c48a40"), birch=("#e0b840", "#d2a63a"), poplar=("#d8c040", "#c8a838")),
                         tree_litter_k=1.0)
_BARK_W = dict(_BARK, oak=("#5e5650", "#2e2a2c", "#1e1a1c"), lime=("#625a54", "#302c2e", "#201c1e"), poplar=("#6e6c66", "#363434", "#222020"))      # lawn 17.3: the bare trees' bark a darker grey-brown in winter light
SEASONS["winter"].update(tree_crown=dict(oak=[("#6a6874", "#2c2a36")], lime=[("#6a6874", "#2c2a36")], birch=[("#6a6874", "#2c2a36")], poplar=[("#6a6874", "#2c2a36")],
                                          spruce=("#2c4a4c", "#3a5c94"), pine=("#2e4a48", "#22406a")),      # Sniper 46 / 27: navy-green needles under the snow
                         tree_far=dict(oak=("#7a6a5a", "#4a4038"), lime=("#7a6a5a", "#4a4038"), birch=("#7a6a5a", "#4a4038"), poplar=("#7a6a5a", "#4a4038")),
                         tree_bark=_BARK_W, tree_bare=True, tree_twig=("#4e4a56", "#221e2a"), tree_snow=("#fff0dc", "#a6badf", 1.7), tree_pool=("#6a84c0", 0.55),
                         tree_litter={}, tree_litter_k=0.0)
SEASONS["spring"].update(tree_crown=dict(oak=[("#a8cc50", "#4e6c22")], lime=[("#b4d058", "#56702a")], birch=[("#c0e070", "#5e8030")], poplar=[("#a4c84c", "#4a6a24")],
                                          spruce=("#4a7a58", "#183044"), pine=("#4a7466", "#1c3240"), blossom=[("#fbeef0", "#c0a2b4")]),
                         tree_far=dict(oak=("#b8e266", "#5c8c38"), lime=("#a4d856", "#4e8232"), birch=("#c8e87a", "#6a9440"), poplar=("#a4d856", "#4e8232")),
                         tree_bark=_BARK, tree_bare=False, tree_twig=("#5a5248", "#2a2620"), tree_snow=None, tree_pool=("#24401a", 0.55),
                         tree_litter={}, tree_litter_k=0.6, tree_petals=("#f8e8ee", "#f2d0dc", "#ffffff"))


# piece 8 WATER keys (NEW keys only; water.py): input colours pre-compensated for AgX MHC + the ground's light (light_out),
# MEASURED on the grabs vs the refs (water.py docstring). wa_tones = (deep, mid, shallow, bed seen through the shallows),
# wa_sky = (sky band colour, k) the lighter mid-channel band (the hour's haze mixed in), wa_far = the far ribbon's tone (+ the
# hour's haze), wa_foam = foam / ripple white, wa_bank = (soil lit, soil dark, mud, wet) the bank strip, wa_lip = the grass
# overhang line at the bank top, wa_wet = the wet band's height above the waterline (m), wa_lift = the water level over
# the normal one (m: high water), wa_self = the water's self-lit share, wa_leaves = floating leaves (share, colours = the
# season's `leaves`), wa_reed = (lit, shade, head) reeds, wa_lily = (lit, shade) lily pads or None, wa_ice = winter only:
# (ice, crack, snow, open water, ice rim). Summer = Czech 24.25 / 22.6 (+ spear 10 shape); autumn / spring / winter = knowledge.
SEASONS["summer"].update(wa_tones=("#43667a", "#4a7084", "#5c8084", "#8a8468"), wa_sky=("#6a8ca0", 0.3), wa_far=("#8ea2b2", 0.85), wa_foam="#f6faf8",
                         wa_bank=("#7e6a58", "#4a3c34", "#8a7a64", "#4e4238"), wa_lip="#3e6a2a", wa_wet=0.07, wa_lift=0.0, wa_self=0.45,
                         wa_leaves=0.0, wa_reed=("#7a9a40", "#3a5222", "#6a4626"), wa_lily=("#6a9a3a", "#355a26"), wa_ice=None)
SEASONS["autumn"].update(wa_tones=("#28465a", "#3a5e70", "#5a6a5c", "#7a6a50"), wa_sky=("#a0b4c8", 0.4), wa_far=("#98a8b8", 0.7), wa_foam="#eef2ee",
                         wa_bank=("#76604e", "#40342c", "#7e6e5a", "#40362e"), wa_lip="#4e6a2e", wa_wet=0.12, wa_lift=0.1, wa_self=0.45,
                         wa_leaves=1.0, wa_reed=("#a88a48", "#5a4a2a", "#4a3220"), wa_lily=("#8a8a3a", "#5a5a26"), wa_ice=None)
SEASONS["spring"].update(wa_tones=("#4a5248", "#6a6a50", "#867a5a", "#6a5a44"), wa_sky=("#a8bccc", 0.35), wa_far=("#a4b0b8", 0.7), wa_foam="#eeeee6",
                         wa_bank=("#5e4430", "#2e2016", "#5a4a38", "#342a20"), wa_lip="#4e8a2a", wa_wet=0.26, wa_lift=0.18, wa_self=0.45,
                         wa_leaves=0.0, wa_reed=("#8aaa48", "#46602a", "#6a4626"), wa_lily=("#7aaa44", "#406a2a"), wa_ice=None)
SEASONS["winter"].update(wa_tones=("#1a2a3a", "#24384a", "#3a5064", "#5a6a7a"), wa_sky=("#c8d4e4", 0.3), wa_far=("#c4d0e2", 0.7), wa_foam="#f4f8fc",
                         wa_bank=("#5a4a40", "#2e2622", "#e8e6e8", "#9aaccc"), wa_lip="#e8eaf0", wa_wet=0.05, wa_lift=0.0, wa_self=0.45,
                         wa_leaves=0.0, wa_reed=("#d2b47a", "#8a6c44", "#4a3626"), wa_lily=None,
                         wa_ice=("#a8c2e0", "#6a84aa", "#fbf3e6", "#22384a", "#eef4fa"))
# ROCKS keys (piece 9, rocks_place.py; the approved rocks.py objects are never edited: these drive the separate objects laid
# on / round them): rk_tufts = grass tufts round the rock feet (x density; 0 = none), rk_leaves = autumn leaves caught at the
# rock / cliff feet (x density; colours = the road's `leaves`), rk_snow = snow caps on the tops (tree_snow's tones), rk_bury =
# share of the small stones + scree buried under the snow, rk_wet = (transmit tint, amount, "streak" | "all"): a see-through
# overlay on the cliff faces that darkens what is under it (spring: wet dark streaks; winter: the dark faces under the caps).
SEASONS["summer"].update(rk_tufts=1.0, rk_leaves=0.0, rk_snow=False, rk_bury=0.0, rk_wet=None)
SEASONS["autumn"].update(rk_tufts=1.0, rk_leaves=1.0, rk_snow=False, rk_bury=0.0, rk_wet=None)
SEASONS["winter"].update(rk_tufts=0.0, rk_leaves=0.0, rk_snow=True, rk_bury=0.8, rk_wet=("#c6c4d2", 1.0, "all"))      # knowledge (no winter rock ref): caps white, faces a step darker + cooler under them
SEASONS["spring"].update(rk_tufts=1.0, rk_leaves=0.0, rk_snow=False, rk_bury=0.0, rk_wet=("#bab2aa", 1.0, "streak"))      # knowledge: wet dark streaks down the faces from the ledges
# piece 10 BOUNDS keys (NEW keys only; bounds.py): bd_hedge = [(lit, shade)] input colours of the hedge's leaf masses (a run
# picks one, a second mixed in; trees.crown_mat draws them like the crowns), bd_dots = (lit, shade, share) red berries
# (autumn) / white blossom (spring) on the sprig tips or None, bd_pole = (lit, mid, shade) the telegraph pole's wood
# (drawn.mat), bd_wire = the wires, bd_snow = snow on the hedge tops, the wall coping and the rails / post tops (tree_snow's
# tones). Summer = Czech 7's hedge bushes (#162e21 / #4e7540 / #83a652), poles Czech 38 (#221d16 / #373335); autumn,
# spring, winter hedges = knowledge (winter: lawn 17.3's snow caps on the hedge tops, the bare twig mass = the trees').
SEASONS["summer"].update(bd_hedge=[("#88be6c", "#40705f"), ("#7cb664", "#3c6a5a"), ("#90c270", "#46765e")], bd_dots=None,
                         bd_pole=("#7a6a5a", "#544a40", "#2e2822"), bd_wire="#2a2622", bd_snow=False)
SEASONS["autumn"].update(bd_hedge=[("#aaa052", "#5a5634"), ("#b88e4c", "#62482e"), ("#8c9a54", "#4c5636"), ("#c4a24e", "#6e5a32")],      # r1 #c89a4a / #b47a3e read one saturated orange beech wall: a mixed hedge is olive / brown / gold
                         bd_dots=("#d0342a", "#6c1418", 0.3), bd_pole=("#74685c", "#504840", "#2c2824"), bd_wire="#2a2622", bd_snow=False)
SEASONS["winter"].update(bd_hedge=[("#9c9094", "#5c5262"), ("#a09088", "#5e5458")], bd_dots=None,      # r1 the trees' twig tones (#6a6874 / #2c2a36) on solid masses came out black under the snow: a bare hedge = a grey-brown twig mass
                         bd_pole=("#6a6058", "#4a4440", "#26222a"), bd_wire="#26242c", bd_snow=True, bd_twig=("#9a8a7e", "#54484c"))      # bd_twig = the bare hedge lace (lit, shade): grey-brown
SEASONS["spring"].update(bd_hedge=[("#b4d864", "#567c2e"), ("#a8d05a", "#4e762a")], bd_dots=("#fbf2f2", "#c4a8b8", 0.42),
                         bd_pole=("#7a6a5a", "#544a40", "#2e2822"), bd_wire="#2a2622", bd_snow=False)
# piece 11 LANE keys (NEW keys only; lane.py): ln_sett = [(colour, weight)] the setts' input tones (cobbleHD's grey-beige
# family, one step paler than cart_50's stone: knowledge, no cobble ref), ln_joint = (joint, moss toward the kerbs),
# ln_grime = how much darker a sett's sides are than its top, ln_wear = the wheel-polished tops, ln_wet = 0..1 (darker,
# a little sheen), ln_snow = (snow, trodden) or None, ln_mud = mud up the sides or None, ln_puddle = puddles in the gutter
# (x amount), ln_bed = (mud, wet middle, half width m) of the ditch's bottom, ln_water = (level over the bed m, half width
# m) of its trickle (water.py's material: ice in winter) or None, ln_earth = (lit, mid, shade) the earth lane (jar_28 mid
# #c09962). Summer dry; autumn wet + leaves (the road's `leaves`); winter snow, trodden lines, ice; spring mud + puddles.
SEASONS["summer"].update(ln_sett=[("#fcd8a8", 3), ("#f0d4b0", 3), ("#f8cc98", 2), ("#e0d4c4", 2), ("#e8c090", 1)], ln_joint=("#7a6a56", "#76844a"),
                         ln_grime=0.35, ln_wear="#fff4e0", ln_wet=0.0, ln_snow=None, ln_mud=None, ln_puddle=0.0,
                         ln_bed=("#6a5a48", "#4e4236", 0.3), ln_water=None, ln_earth=("#ffd696", "#f2c084", "#d6a26c"))
SEASONS["autumn"].update(ln_sett=[("#ead4b2", 3), ("#dccab2", 3), ("#e6c8a0", 2), ("#cecac4", 2), ("#dabc96", 1)], ln_joint=("#3e3632", "#4e5e34"),
                         ln_grime=0.35, ln_wear="#c8c4c0", ln_wet=1.0, ln_snow=None, ln_mud=None, ln_puddle=0.8,
                         ln_bed=("#4e4438", "#2e2a2c", 0.32), ln_water=(0.05, 0.16), ln_earth=("#c4a888", "#b09474", "#8c745c"))
SEASONS["winter"].update(ln_sett=[("#c8c2ba", 3), ("#bcb8b4", 3), ("#c6baa8", 2), ("#b4b6bc", 2), ("#beb09c", 1)], ln_joint=("#f4f6fa", "#e8ecf4"),
                         ln_grime=0.3, ln_wear="#b8b4b0", ln_wet=1.0, ln_snow=("#fbf6ee", "#b8c4dc"), ln_mud=None, ln_puddle=0.0,
                         ln_bed=("#e8eef8", "#c8d4ea", 0.3), ln_water=(0.06, 0.2), ln_earth=("#fdf6ea", "#f4f0ea", "#d8deec"))
SEASONS["spring"].update(ln_sett=[("#f4d8b0", 3), ("#e6d2b6", 3), ("#f0cca0", 2), ("#d8d0c6", 2), ("#e0c098", 1)], ln_joint=("#4e3e30", "#5e7a34"),
                         ln_grime=0.4, ln_wear="#e4dccc", ln_wet=0.6, ln_snow=None, ln_mud="#6a5444", ln_puddle=1.0,
                         ln_bed=("#4a3e32", "#2e2a2a", 0.32), ln_water=(0.08, 0.2), ln_earth=("#94785c", "#7e6448", "#62503c"))
# piece 12 NO-MAN'S-LAND keys (NEW keys only; nml.py): input colours (AgX MHC pre-compensated, measured in nml.py's docstring).
# NO ref has a crater, churned mud or water in a hole: knowledge in the house style; earth tones from czech_10 / czech_22.6 /
# bell_42. nml_mud / nml_rim = (lit, mid, shade) of the churned mud / the paler thrown earth on the lips, nml_blot = wetter
# blotches, nml_pit = deep in a bowl, nml_wetrim = the wet band over a waterline, nml_wet = (tone, k) wet patches or None,
# nml_grass = (straw, shade, amount) dead grass between the holes, nml_crack = (tone, k) dried-mud cracks or None,
# nml_shoot = (green, share) weeds / shoots or None, nml_snow = winter: how steep / lipped before the mud shows, nml_fill =
# (water level x depth, share of craters holding water), nml_wa = water.py keys overridden for crater water (muddy margin,
# sky middle), nml_tuft = [(parts.meadow kind, tall, amount)], nml_clod = [(lit, mid, shade)] clod tones, nml_clod_k = amount.
SEASONS["summer"].update(nml_mud=("#b89c7c", "#9a7e60", "#6e5846"), nml_rim=("#c49e76", "#a6825e", "#7a5e46"), nml_blot="#8a6a4c", nml_pit="#2e2018",
                         nml_wetrim="#4a3626", nml_wet=None, nml_grass=("#cdb46e", "#86703e", 0.55), nml_crack=("#3c2a1e", 0.9), nml_shoot=("#7ca83e", 0.1),
                         nml_snow=None, nml_fill=(0.14, 0.25), nml_wa=dict(wa_tones=("#566a6c", "#64787c", "#7a6c52", "#6a5840"), wa_sky=("#aac6de", 0.8)),
                         nml_tuft=[("dry", (0.12, 0.34), 1.0), ("green", (0.1, 0.26), 0.3)], nml_clod=[("#a88a6a", "#8a6e54", "#5a4636"), ("#9a7c5e", "#7c624a", "#4e3c2e")], nml_clod_k=1.0)
SEASONS["autumn"].update(nml_mud=("#8a6a50", "#6c5040", "#46342a"), nml_rim=("#9c7454", "#7e5c42", "#54402e"), nml_blot="#4a382c", nml_pit="#1e1612",
                         nml_wetrim="#2a201a", nml_wet=("#3e3430", 0.85), nml_grass=("#a8935a", "#5e5032", 0.4), nml_crack=None, nml_shoot=None,
                         nml_snow=None, nml_fill=(0.5, 0.92), nml_wa=dict(wa_tones=("#3c4c58", "#506470", "#6a6050", "#5a4a3a"), wa_sky=("#b4c4d4", 0.75), wa_leaves=0.0),
                         nml_tuft=[("dry", (0.12, 0.32), 0.9)], nml_clod=[("#8a6a50", "#6a5040", "#3e2e24"), ("#7a5c44", "#5c4434", "#36281e")], nml_clod_k=1.0)
SEASONS["winter"].update(nml_mud=("#6e5444", "#584236", "#3a2c24"), nml_rim=("#7e5e48", "#644a38", "#42322a"), nml_blot="#4a382c", nml_pit="#2a2026",
                         nml_wetrim="#3a2e2a", nml_wet=None, nml_grass=("#a89068", "#6a5a44", 0.12), nml_crack=None, nml_shoot=None,
                         nml_snow=0.62, nml_fill=(0.45, 0.9), nml_wa=dict(),
                         nml_tuft=[("dry", (0.1, 0.28), 0.25)], nml_clod=[("#f4efe8", "#c8d2e4", "#8ea4cc"), ("#6e5444", "#584236", "#3a2c24")], nml_clod_k=0.5)
SEASONS["spring"].update(nml_mud=("#927058", "#765a46", "#4e3a2e"), nml_rim=("#a27a58", "#846246", "#584232"), nml_blot="#4e3c30", nml_pit="#221a16",
                         nml_wetrim="#2e241e", nml_wet=("#46382e", 0.6), nml_grass=("#a8985e", "#5e5634", 0.45), nml_crack=None, nml_shoot=("#8cd04a", 0.4),
                         nml_snow=None, nml_fill=(0.55, 0.95), nml_wa=dict(wa_tones=("#46525a", "#5a6a72", "#706852", "#5e4e3c"), wa_sky=("#b8c8d6", 0.75)),
                         nml_tuft=[("dry", (0.1, 0.3), 0.6), ("green", (0.06, 0.18), 0.7)], nml_clod=[("#927058", "#765a46", "#4a382c"), ("#846450", "#684e3e", "#3e2e24")], nml_clod_k=1.0)
# piece 12 fix round (NEW nml_* keys only): nml_stone = stone grit in the crater walls, nml_tide = the muddy tide mark over
# the water (where it stood higher) or None (knowledge: no ref)
SEASONS["summer"].update(nml_stone="#c8bca6", nml_tide="#b09a7a")
SEASONS["autumn"].update(nml_stone="#a49a8a", nml_tide="#8e7a64")
SEASONS["winter"].update(nml_stone="#9a9286", nml_tide=None)
SEASONS["spring"].update(nml_stone="#aca290", nml_tide="#8c7a64")
