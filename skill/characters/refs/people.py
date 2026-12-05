# REFERENCE PEOPLE (tutorial step 4: "recreate that character as close as possible ... put its version next to the
# reference frame and compare them side by side"). Each is a person of a reference video, read off the frame named
# beside it. Build:  blender -b --factory-startup --python ../cast.py -- build people.py   -> out/CAST.jpg
# Side by side:      python ref_sheet.py                                                 -> out/REFPEOPLE_vs_REF.jpg
OUTFITS.update({
    # THE BOSS, "Why Perfect Railroads Don't Work" frame 495 (16.5 s). Measured on that frame, in head widths (head 295 px wide, 236 high):
    #   hat: dome 0.86 wide and 0.34 high, brim 1.19 wide, brim line about 0.1 under the top of the head, tilted 7 degrees (screen right lower),
    #        a thin darker band just over the brim. Dark hair at the screen-right side of the head, from the hat to nearly half way down.
    #   body: 1.05 wide, top 0.06 above the chin, bottom 0.91 under it. Shirt V 0.2 wide at the top, 0.34 long, to a point.
    #   4 gold buttons at 0.42, 0.54, 0.73, 0.84 under the chin, about 0.075 across. Chain from the 2nd button 0.34 to screen right, hanging 0.14.
    #   pocket slits about 0.15 wide: one upper on screen left (0.21 under the chin), two lower (0.59 under the chin). No bow tie.
    #   colours sampled: cloth #cfa42f, shirt #f2f0eb, buttons #ead382, slits #977128, hat #433c4a, band #322838, hair #4c3f47, head #fcf7f4.
    "ref_boss": dict(build="squat", skin="#fcf7f4", vest="#cfa42f", jacket="#f2f0eb", v=(0.2, 0.38, 0.015), first_button=0.43, pants="#2a2630", boots="#2a2630",
                     buttons="#ead382", button_r=0.038, body_shadow=0.24, chain="#ead382", chain_run=(0.64, 0.11, 0.58), chain_links=True, slits="#977128",
                     hat="bowler", cap="#433c4a", band="#322838", brim=0.57, bowler=dict(dome_w=0.41, dome_h=0.36, sit=0.05, band_z=0.07, band_h=0.035, tilt=-7),
                     side_hair="#4c3f47", back="#4c3f47", face_on="angry"),
    # THE MIRROR MAN, "How a Mirror Rigged a Horse Race" frame 225 (7.5 s). Head 374 px wide, 325 high. In head widths:
    #   hat: thin dark brim 0.68 wide, lying on the top of the head; crown 0.45 wide and 0.2 high, brown, with a pale band round its lower part;
    #        crooked by about 5 degrees (screen right higher).
    #   bow tie: 0.47 wide, 0.2 high, its middle 0.15 under the chin; puffy red wings with about 6 white dots each, a square knot 0.12 across.
    #   body: mint, about 0.65 wide with straight sides, bottom 0.91 under the chin; a darker band down its screen-right side.
    #   colours: body #6ae4c4 (sampled); hat and bow from toon_bl.study, which was measured on this man earlier.
    "ref_mirror": dict(face_on="smug", build="slim", skin="#f6f4f8", jacket="#6ae4c4", body_shadow=0.24, bow="#dc2c40", dots="#ffffff", bow_style="puffy",
                       pants="#2a2630", boots="#2a2630", hat="boater", cap="#6b4526", band="#dcc48e", hat_tilt=5),
    # THE TICKETS MAN, "He Could Spot Winning Tickets Just by Looking" frame 450 (15 s). Head 438 px wide. Read at full size:
    #   hair: covers the top of the head; at the screen-left edge it comes down to about 42 % of the head's height, rises to a parting
    #         about 0.17 left of the middle (18 % down), then sweeps in one curve down to about 40 % at the screen-right edge; strand lines follow the sweep.
    #   body: a mustard jacket hanging open over a blue shirt with darker stripes, about a quarter of the head wide at the chest;
    #         a red lanyard from the neck to a white badge with a bar code. His body below the chest is behind a desk in every close frame.
    #   colours: jacket #e49c19, lanyard #b92620, head #fcebdb (sampled under a warm lamp); hair and the two blues by eye from the full-size frame.
    "ref_tickets": dict(face_on="smug", skin="#fbf3ea", jacket="#e49c19", body_shadow=0.24, open_shirt="#3f66c8", stripes="#2c4a9c", lanyard="#c8262a",
                        pants="#2a2630", boots="#2a2630", hat="hair", hair="#8c4418", part="sweep", back="#8c4418"),
})
