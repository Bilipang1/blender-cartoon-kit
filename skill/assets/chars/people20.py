# STEP 4b (resource pack, user 2026-12-04): "20 unique characters including 10 females, with their 360 degree sheets",
# list approved as designed + "some dress or uniform variations as well" (picked: ~10 of them get a second, historical
# outfit = 30 rows). Lane: WW1/WW2 + scientists. Read by charkit.get(name, KITS[name], outfits=<this file>) with
# {"OUTFITS": cast.OUTFITS} in the globals; KITS / MEN / WOMEN are read by people20_show.py. NOT in library.blend.
# arm_k 1.5 = human-length arms (user 2026-12-03). No kit scarf in a hero red: the hero colour is chosen per film.
_K = dict(arm_k=1.5)
_TOMMY = dict(_K, jacket="#8a7c50", pants="#776b46", trousers=True, boots="#3a2c1e", buttons="#5a4e30", pockets=True, hat="brodie", cap="#6e6a48")
_POILU = dict(_K, jacket="#7a8fa8", pants="#6e8098", trousers=True, boots="#2a2420", buttons="#b8a060", pockets=True, hat="pot", cap="#6c8098")
_FELD = dict(_K, jacket="#6f7560", pants="#5e6350", trousers=True, boots="#2a221c", buttons="#a8a89a", pockets=True, cap="#6a7058")
_GEN = dict(_K, jacket="#9a8656", pants="#8c7a52", trousers=True, boots="#4a2c1a", buttons="#c9a84a", pockets=True, tabs="#c8322a", sam="#6a3a1e", cross=True)
_W = dict(_K, boots="#3a2a20")
OUTFITS.update({
    # ---- the 10 men
    "p20_tommy": {**_TOMMY, "skin": "#f8e8d8", "moustache": "#4a3020", "stache": "bar", "back": "#4a3020"},
    "p20_poilu": {**_POILU, "build": "slim", "skin": "#f6e6d6", "face": dict(long=1.12, narrow=0.9, nose=True), "moustache": "#2a2020", "stache": "neat", "back": "#2a2020"},
    "p20_feldwebel": {**_FELD, "build": "fat", "skin": "#f8e2d6", "face": dict(long=0.92, narrow=1.1, jaw=2.4, folds=True), "hat": "stahl", "moustache": "#6a4a2a", "stache": "walrus", "back": "#6a4a2a"},
    "p20_sepoy": {**_TOMMY, "build": "tall", "skin": "#c89a72", "face": dict(long=1.1, narrow=0.94, nose=True), "hat": None, "back": "#c89a72"},
    "p20_pilot": {**_K, "skin": "#fcf5ec", "jacket": "#6e4a30", "pants": "#5e5a40", "trousers": True, "boots": "#3a2a22", "buttons": "#3a2a22", "hat": "tanker", "cap": "#6a4a32", "collar": True, "back": "#6a4a32"},
    "p20_general": {**_GEN, "build": "tall", "skin": "#fbf2e6", "face": dict(long=1.25, narrow=0.84, taper=-0.06, nose=True, ears=True), "hat": "visor", "cap": "#8a7a50", "band": "#c8322a",
                    "badge": "#e2b14a", "moustache": "#b8b2aa", "stache": "neat", "glasses": "#3a3440", "back": "#8a847c",
                    "ribbons": ["#c8322a/#f4f2ea/#1e3a8a", "#e8c84a/#2a6a3a/#e8c84a", "#7a1e2a/#1e2a5a"]},
    "p20_scientist": {**_K, "build": "slim", "skin": "#fbeee2", "face": dict(long=1.08, narrow=0.92, ears=True), "jacket": "#d4dce2", "pants": "#4a4652", "trousers": True, "boots": "#2a2228",
                      "buttons": "#b8bcc2", "pockets": True, "bow": "#2a3a6a", "glasses": "#3a3440", "hat": "hair", "hair": "#e4e0d8", "tufts": "#e4e0d8", "back": "#e4e0d8"},
    "p20_farmer": {**_K, "build": "stout", "skin": "#f6dcc8", "face": dict(long=0.95, narrow=1.06, nose=True, ears=True, folds=True), "jacket": "#e4dcc6", "vest": "#5a4a3a", "pants": "#6a5a42",
                   "trousers": True, "boots": "#3a2a20", "buttons": "#4a3a2a", "hat": "fedora", "cap": "#4a4038", "moustache": "#b8b0a4", "stache": "bar", "back": "#b8b0a4"},
    "p20_boy": {**_K, "build": "kid", "skin": "#fcefe2", "jacket": "#7a6a4a", "open_shirt": "#f2eee4", "pants": "#5a5048", "boots": "#3a2a20", "buttons": "#4a3a2a",
                "hat": "hair", "hair": "#c07838", "part": "sweep", "back": "#c07838"},
    "p20_mechanic": {**_K, "build": "squat", "skin": "#f4e0cc", "face": dict(long=0.9, narrow=1.08, jaw=2.5, ears=True), "jacket": "#3e5c88", "pants": "#3a5480", "trousers": True,
                     "boots": "#2a2220", "buttons": "#9aa0a8", "pockets": True, "hat": "visor", "cap": "#2a2a32", "band": "#2a2a32", "badge": "#9aa0a8", "back": "#3a2a20"},
    # ---- the 10 women (x lashes on all, blush on some: KITS)
    "p20_nurse": {**_W, "skin": "#fbeee4", "jacket": "#5a7ab0", "dress": "#5a7ab0", "hem": 0.75, "pants": "#3a3440", "buttons": "#f0e8d8", "hat": "hair", "hair": "#6a4a32", "back": "#6a4a32"},
    "p20_munitions": {**_W, "build": "slim", "skin": "#f9eadc", "jacket": "#b8a070", "pants": "#a8925e", "trousers": True, "buttons": "#6a5a3a", "pockets": True, "hat": None, "back": "#f9eadc"},
    "p20_landgirl": {**_W, "skin": "#f6e2cc", "face": dict(long=0.96, narrow=1.02), "jacket": "#4e6e3e", "pants": "#a08860", "trousers": True, "boots": "#4a3424", "buttons": "#3a4a2a",
                     "hat": "fedora", "cap": "#6a5038", "back": "#a8702a"},
    "p20_operator": {**_W, "build": "slim", "skin": "#fbf0e6", "jacket": "#f4f2ea", "vest": "#26305a", "dress": "#26305a", "hem": 0.72, "pants": "#2a2a34", "buttons": "#f0e8d8",
                     "hat": "hair", "hair": "#2a2020", "long_hair": True, "back": "#2a2020"},
    "p20_scientist_w": {**_W, "skin": "#f8e8dc", "face": dict(long=1.06, narrow=0.92), "jacket": "#d4dce2", "dress": "#d4dce2", "hem": 0.6, "pants": "#4a4652", "buttons": "#b8bcc2",
                        "pockets": True, "glasses": "#3a3440", "hat": "hair", "hair": "#3a2a22", "back": "#3a2a22"},
    "p20_grandma": {**_W, "build": "fat", "skin": "#f8e4d8", "face": dict(long=0.94, narrow=1.08, folds=True), "jacket": "#6a3a5a", "dress": "#6a3a5a", "hem": 0.85, "pants": "#3a3440",
                    "buttons": "#e0d8c8", "glasses": "#5a4a4a", "hat": "hair", "hair": "#dcd8d0", "back": "#dcd8d0"},
    "p20_resistance": {**_W, "build": "tall", "skin": "#f9ece0", "face": dict(long=1.1, narrow=0.9, taper=-0.15), "jacket": "#a08458", "dress": "#a08458", "hem": 0.55, "pants": "#3a3440",
                       "buttons": "#4a3a2a", "sam": "#5a3a22", "hat": "hair", "hair": "#241c1c", "long_hair": True, "back": "#241c1c"},
    "p20_aviator": {**_W, "skin": "#fcf2e8", "jacket": "#6a4630", "pants": "#5e5a40", "trousers": True, "buttons": "#3a2a22", "hat": "tanker", "cap": "#5a3a26", "collar": True, "back": "#8a5a3a"},
    "p20_lady": {**_W, "build": "slim", "skin": "#fdf2ea", "jacket": "#e6a2b2", "dress": "#e6a2b2", "hem": 0.75, "pants": "#3a3440", "buttons": "#f4f0e6", "hat": "fedora", "cap": "#e2cf9e",
                 "band": "#c85a7a", "hair": "#8a5a3a", "long_hair": True, "back": "#8a5a3a"},
    "p20_teacher": {**_W, "build": "slim", "skin": "#f6e6da", "face": dict(long=1.08, narrow=0.92), "jacket": "#4a6a4a", "dress": "#4a6a4a", "hem": 0.8, "pants": "#3a3440", "buttons": "#e0d8c8",
                    "glasses": "#3a3440", "hat": "hair", "hair": "#6a4a32", "part": "sweep", "back": "#6a4a32"},
})
OUTFITS.update({      # ---- the second outfits (historical): the greatcoats, the dress caps, the other jobs
    "p20_tommy_coat": {**OUTFITS["p20_tommy"], "jacket": "#7a6c44", "dress": "#7a6c44", "hem": 0.5, "buttons": "#c9a84a", "pockets": False},                    # 1914 greatcoat
    "p20_poilu_coat": {**OUTFITS["p20_poilu"], "dress": "#7a8fa8", "hem": 0.55, "pockets": False},                                                                 # the capote, skirts buttoned back
    "p20_feldwebel_cap": {**OUTFITS["p20_feldwebel"], "hat": "visor", "cap": "#6a7058", "band": "#8a2a2a", "badge": "#d9dde0"},                                     # the peaked field cap
    "p20_general_coat": {**OUTFITS["p20_general"], "jacket": "#8a7a50", "dress": "#8a7a50", "hem": 0.6, "ribbons": None},                                           # the British warm
    "p20_scientist_suit": {**OUTFITS["p20_scientist"], "jacket": "#f4f2ea", "vest": "#5a4a3a", "suit": "#4a3a2e", "bow": None, "tie": "#2a3a6a", "pockets": False,
                           "hat": "bowler", "cap": "#2a2228", "chain": "#e2b14a"},                                                                                  # off to the lecture
    "p20_pilot_rfc": {**OUTFITS["p20_pilot"], "jacket": "#8a7c50", "pants": "#776b46", "buttons": "#c9a84a", "pockets": True, "collar": False, "hat": "visor",
                      "cap": "#8a7c50", "band": "#6a5a38", "badge": "#e2b14a", "moustache": "#6a4a32", "stache": "neat"},                                          # RFC tunic, off duty
    "p20_nurse_cape": {**OUTFITS["p20_nurse"]},                                                                                                                     # + the navy cape (kit)
    "p20_munitions_coat": {**OUTFITS["p20_munitions"], "dress": "#b8a070", "hem": 0.6},                                                                             # the long overall coat
    "p20_lady_evening": {**OUTFITS["p20_lady"], "jacket": "#3a7a6a", "dress": "#3a7a6a", "hem": 0.85, "hat": "hair", "long_hair": False},                         # an evening out, hair up
    "p20_aviator_uniform": {**OUTFITS["p20_aviator"], "jacket": "#2a3458", "dress": "#2a3458", "hem": 0.6, "trousers": False, "pants": "#2a2a34", "buttons": "#c9a84a",
                            "collar": False, "hat": "visor", "cap": "#2a3458", "band": "#2a3458", "badge": "#e2b14a", "hair": "#8a5a3a", "long_hair": True},           # ATA uniform
})

OUTFITS.update({      # ---- round 4 (user 2026-12-04: "More different outfits for the males"): a third look for most men
    "p20_tommy_bd": {**OUTFITS["p20_tommy"], "jacket": "#7d6e48", "pants": "#6e6040", "buttons": "#4a4030", "cap": "#5e6248"},                                    # 1940 battledress
    "p20_poilu_1914": {**OUTFITS["p20_poilu"], "jacket": "#2e3e6e", "pants": "#a8322a", "hat": "visor", "cap": "#a8322a", "band": "#2e3e6e", "badge": "#d8b45a",
                       "buttons": "#c9a84a"},                                                                                                                    # August 1914: red trousers + kepi
    "p20_sepoy_coat": {**OUTFITS["p20_sepoy"], "dress": "#8a7c50", "hem": 0.5, "pockets": False, "buttons": "#c9a84a"},                                         # Flanders winter greatcoat
    "p20_pilot_raf": {**OUTFITS["p20_pilot"], "jacket": "#4e5e7e", "pants": "#4a5878", "buttons": "#c9a84a", "pockets": True, "collar": False, "hat": "visor",
                      "cap": "#4e5e7e", "band": "#2a2a30", "badge": "#e2b14a", "moustache": "#6a4a32", "stache": "bar"},                                          # 1940 RAF blue, handlebar moustache
    "p20_farmer_sunday": {**OUTFITS["p20_farmer"], "jacket": "#f2eee4", "vest": "#4a4a52", "suit": "#3e3e48", "tie": "#7a2a2a", "pants": "#3e3e48", "cap": "#2a2a30"},     # Sunday best
    "p20_boy_scout": {**OUTFITS["p20_boy"], "jacket": "#a89464", "open_shirt": None, "pockets": True, "pants": "#8a7a52", "hat": "fedora", "cap": "#8a7a50"},     # scout: campaign hat
    "p20_mechanic_tank": {**OUTFITS["p20_mechanic"], "jacket": "#2e3036", "pants": "#2e3036", "hat": "tanker", "cap": "#2a2a2a", "goggle": "#8a8c88"},           # tank crew overalls + padded helmet
})

_SOLDIER = dict(rim=1, contact=1, puttees=1, webbing=1)
_P = dict(rim=1, contact=1)
_L = dict(lashes=1)
KITS = {
    "p20_tommy": dict(_SOLDIER), "p20_tommy_coat": dict(_SOLDIER, webbing=1),
    "p20_poilu": dict(_SOLDIER, puttee_col="#5e6e84", x=dict(crest="#6c8098")), "p20_poilu_coat": dict(_SOLDIER, puttee_col="#5e6e84", x=dict(crest="#6c8098")),
    "p20_feldwebel": dict(_P, webbing=1), "p20_feldwebel_cap": dict(_P, webbing=1),
    "p20_sepoy": dict(_SOLDIER, x=dict(turban="#d8c8a0", beard="#2a2220")),
    "p20_pilot": dict(_P, scarf="#f4f2ea"), "p20_pilot_rfc": dict(_P),
    "p20_general": dict(_P), "p20_general_coat": dict(_P),
    "p20_scientist": dict(_P), "p20_scientist_suit": dict(_P),
    "p20_farmer": dict(_P, face=("blush",)),
    "p20_boy": dict(_P, face=("blush",), x=dict(freckles=1)),
    "p20_mechanic": dict(_P, face=("stubble",)),
    "p20_nurse": dict(_P, face=("blush",), x=dict(_L, nurse="#f4f2ea", cross="#c8322a", apron="#f4f2ea")),
    "p20_nurse_cape": dict(_P, face=("blush",), x=dict(_L, nurse="#f4f2ea", cross="#c8322a", apron="#f4f2ea", shawl="#2a3458")),
    "p20_munitions": dict(_P, x=dict(_L, headscarf="#2f5a8a", dots="#f4f2ea")),
    "p20_munitions_coat": dict(_P, x=dict(_L, headscarf="#e8e0cc")),
    "p20_landgirl": dict(_P, face=("blush",), x=dict(_L, braids="#a8702a", tie="#4e6e3e")),
    "p20_operator": dict(_P, x=dict(_L, headset="#2a2a30")),
    "p20_scientist_w": dict(_P, x=dict(_L, bun="#3a2a22")),
    "p20_grandma": dict(_P, face=("blush",), x=dict(_L, bun="#dcd8d0", shawl="#c8b89a")),
    "p20_resistance": dict(_P, x=dict(_L, beret="#2a2a30")),
    "p20_aviator": dict(_P, scarf="#f4f2ea", face=("blush",), x=dict(_L)), "p20_aviator_uniform": dict(_P, x=dict(_L)),
    "p20_lady": dict(_P, face=("blush",), x=dict(_L, pearls=1)), "p20_lady_evening": dict(_P, face=("blush",), x=dict(_L, pearls=1, bun="#8a5a3a")),
    "p20_teacher": dict(_P, x=dict(_L, bun="#6a4a32")),
}
KITS.update({
    "p20_tommy_bd": dict(_P, webbing=1), "p20_poilu_1914": dict(_SOLDIER, puttee_col="#2e3e6e"), "p20_sepoy_coat": dict(KITS["p20_sepoy"]),
    "p20_pilot_raf": dict(_P), "p20_farmer_sunday": dict(_P, face=("blush",)), "p20_boy_scout": dict(_P, scarf="#2f8fb4", face=("blush",), x=dict(freckles=1)),
    "p20_mechanic_tank": dict(_P, face=("stubble",)),
})
MEN = ["p20_tommy", "p20_tommy_coat", "p20_tommy_bd", "p20_poilu", "p20_poilu_coat", "p20_poilu_1914", "p20_feldwebel", "p20_feldwebel_cap", "p20_sepoy", "p20_sepoy_coat",
       "p20_pilot", "p20_pilot_rfc", "p20_pilot_raf", "p20_general", "p20_general_coat", "p20_scientist", "p20_scientist_suit", "p20_farmer", "p20_farmer_sunday",
       "p20_boy", "p20_boy_scout", "p20_mechanic", "p20_mechanic_tank"]
# UNIQUE TRAITS (user 2026-12-04: "more unique characteristics please"): one person = one mark, on every outfit of theirs
TRAITS = {"p20_tommy": dict(cig=1), "p20_poilu": dict(pipe=1), "p20_feldwebel": dict(scar=1), "p20_sepoy": dict(medal=1), "p20_pilot": dict(eyepatch=1),
          "p20_general": dict(cigar=1), "p20_scientist_suit": dict(pencil=1), "p20_scientist": dict(pencil=1), "p20_farmer": dict(mole=1, bags=1), "p20_boy": dict(plaster=1),
          "p20_mechanic": dict(smudge=1), "p20_nurse": dict(bags=1), "p20_munitions": dict(smudge=1), "p20_landgirl": dict(plaster=1), "p20_operator": dict(earrings=1),
          "p20_scientist_w": dict(pencil=1), "p20_grandma": dict(earrings=1), "p20_resistance": dict(cig=1), "p20_aviator": dict(freckles=1), "p20_lady": dict(mole=1),
          "p20_teacher": dict(brooch=1)}
_BASE = lambda n: next((b for b in sorted(TRAITS, key=len, reverse=True) if n == b or (n.startswith(b + "_") and n not in TRAITS)), None)
WOMEN = ["p20_nurse", "p20_nurse_cape", "p20_munitions", "p20_munitions_coat", "p20_landgirl", "p20_operator", "p20_scientist_w", "p20_grandma", "p20_resistance",
         "p20_aviator", "p20_aviator_uniform", "p20_lady", "p20_lady_evening", "p20_teacher"]
# UNIFORM DETAIL (round 5, user 2026-12-04: "they look too basic"; the tommy test approved "Yeah okay", roll-out "do it here"):
# charkit.uniform() on every uniform; civilians (pilot's leather coat, scientist, farmer, boy) keep their clothes plain.
_BR = dict(badges="#c9a84a")
UNI = {"p20_tommy": _BR, "p20_tommy_coat": _BR, "p20_tommy_bd": _BR,
       "p20_poilu": dict(badges="#3a4a7a", brass="#b8a060"), "p20_poilu_coat": dict(badges="#3a4a7a", brass="#b8a060"),
       "p20_poilu_1914": dict(badges="#a8322a", brass="#c9a84a"),
       "p20_feldwebel": dict(lace="#c9a84a", brass="#a8a89a"), "p20_feldwebel_cap": dict(lace="#c9a84a", brass="#a8a89a"),
       "p20_sepoy": _BR, "p20_sepoy_coat": _BR,
       "p20_pilot_rfc": dict(_BR, wings="#e8e4d8"), "p20_pilot_raf": dict(_BR, wings="#e8e4d8"),
       "p20_general": dict(), "p20_general_coat": dict(),
       "p20_mechanic": dict(titles=0), "p20_mechanic_tank": dict(titles=0), "p20_boy_scout": dict(titles=0)}
for _n, _u in UNI.items(): KITS[_n]["uni"] = dict(_u)
for _n in WOMEN: KITS[_n]["shoes"] = 1
for _n in MEN + WOMEN:
    if _BASE(_n): KITS[_n]["x"] = dict(KITS[_n].get("x") or {}, **TRAITS[_BASE(_n)])      # (user 2026-12-04 "no side profile legs of the women")
assert set(MEN + WOMEN) == set(KITS) and all(k in OUTFITS for k in KITS), "every person has an outfit and a kit"
