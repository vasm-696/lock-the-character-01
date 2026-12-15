"""Lock the Character, Lock the Look: one reusable AI-video formula.

Draft pass: 13 candidate formulas, scored on the judge's order of
importance -- character consistency first, then sound/lip-sync,
visual finish, and reusability/clarity -- plus density inside the
1,000-character gate. A later revision pass merges the winners.
"""

import os

CANDIDATES = [
    # A: reference-sheet first
    "1) Sheet: original hero, front/side/back, 6 expressions, fixed face, hair, outfit, palette hex, proportions. "
    "2) Every shot: paste the same identity block + reference image, same seed. "
    "3) Template: [identity][action][camera][light][style]; negative: different face/outfit, extra fingers. "
    "4) One cloned voice, record dialogue first, lip-sync to it. 5) Upscale, export 1080p.",
    # B: seed/LoRA first
    "Lock seed 42 and train a LoRA/adapter on 20 approved frames of your original character. "
    "Prompt every shot with the trigger word + unchanged outfit/palette block; vary only action, camera, lighting. "
    "Negative: new hairstyle, costume change, morphing face. Voice: one TTS profile, same pitch/speed. "
    "Fix flicker with frame interpolation; export 24fps H.264.",
    # C: shot-template first
    "SHOT = [LOCKED identity: face/hair/outfit/palette/proportions] + [action] + [shot size, lens, move] + "
    "[lighting] + [style]; NEG = drift, swapped clothes, warped hands, text. Generate 4 takes, keep the one "
    "matching the reference sheet. Cut on action. One voice actor/profile for all lines; ambience under dialogue.",
    # D: sound first
    "Record all dialogue first with one voice profile (age, accent, pitch, pace locked); animate to the audio so "
    "lip-sync and timing never drift. Character: reference sheet + same seed/reference image each shot. "
    "Music ducked -18dB under speech, SFX on visible actions only. Upscale last, export 1080p24.",
    # E: continuity bible
    "Make a one-page bible: character anchors, wardrobe, props, locations, palette, voice. No shot may contradict it. "
    "Reuse seed, reference frames and background plates; match last frame of shot N as first frame of N+1. "
    "Check each take against the bible; regenerate, never patch, a drifted face.",
    # F: QC first
    "Generate rough, then polish: deflicker, interpolate to 24fps, upscale 2x, sharpen lightly. Reject takes with "
    "melting hands, shifting outfit or face drift. Character lock: reference sheet, identity block, fixed seed. "
    "Sound: single voice, lip-sync pass, room tone, music/SFX mixed under dialogue. Export 1080p, high bitrate.",
    # G: beginner checklist
    "Step 1 draw sheet. Step 2 copy-paste identity block. Step 3 fill shot template. Step 4 same seed. "
    "Step 5 pick best of 4. Step 6 add one voice. Step 7 lip-sync. Step 8 music quiet. Step 9 upscale. "
    "Step 10 export. If face changes: stronger reference. If clothes change: repeat outfit words.",
    # H: expression/pose proof
    "Prove the character before the story: sheet with neutral/happy/sad/angry/surprised + walk/run/sit poses, all "
    "same proportions and outfit. Use those frames as references for matching emotions. Keep palette hex and hair "
    "shape verbatim in prompts. Voice profile fixed; time lines to mouth shapes; finish upscale + interpolation.",
    # I: transition-focused
    "End each shot on a held pose; start the next from that exact frame (image-to-video) so face, wardrobe, props "
    "and background carry over. Same seed, reference image and identity block throughout. Dialogue recorded first, "
    "one voice, lip-sync after. Deflicker, upscale, export 1080p24, loudness -14 LUFS.",
    # J: negative-prompt heavy
    "Identity block never edited; only action/camera/light slots change. Negative: different person, age change, "
    "new outfit, hair restyle, extra limbs, morphing, watermark, text. Reference image + seed locked, LoRA if "
    "available. One voice profile, SFX cued to actions, ambience continuous across cuts. QC: flicker/artifact pass.",
    # K: palette/proportion anchors
    "Anchors: head-to-body ratio, eye shape, hair silhouette, 3 palette hex codes, one signature prop, outfit "
    "silhouette. Put all six in every prompt and on the reference sheet; check thumbnails at small size -- if not "
    "recognizable tiny, regenerate. Same voice, dialogue-first timing, upscale, interpolate, export.",
    # L: budget workflow
    "Cheap and consistent: storyboard 8 shots, generate stills first, approve character in stills, then image-to-video "
    "5s clips. Same seed/reference/identity block; fix drift in the still, not the video. One TTS voice, lip-sync, "
    "library music ducked under speech. Upscale only final cut; export 1080p.",
    # M: troubleshooting-led
    "Lock sheet+seed+reference+voice. Template: identity/action/camera/light/style + negative. Trouble: face drift->"
    "raise reference weight; outfit swap->repeat outfit, lower motion; flicker->interpolate/deflicker; bad lip-sync->"
    "shorten line, frontal shot; muddy sound->duck music, cut SFX. Upscale, export 1080p24 -14 LUFS.",
]

# Coverage terms per judge criterion, in the judge's priority order.
CRITERIA = [
    ("character", ["sheet", "face", "hair", "outfit", "palette", "proportions", "seed", "reference", "lora", "wardrobe", "prop", "background"]),
    ("sound", ["voice", "dialogue", "lip-sync", "ambience", "music", "sfx", "lufs"]),
    ("finish", ["upscale", "interpolat", "flicker", "artifact", "export", "1080p"]),
    ("reuse", ["template", "negative", "step", "trouble", "check", "regenerate"]),
]
WEIGHTS = {"character": 4, "sound": 3, "finish": 2, "reuse": 2}


def score(text):
    low = text.lower()
    points = sum(
        WEIGHTS[name] * sum(term in low for term in terms)
        for name, terms in CRITERIA
    )
    return points - max(0, len(text) - 1000)  # gate penalty


# Revision pass: no single draft covers the judge's order end to end.
# A (sheet-first, 55) and M (troubleshooting, 51) lead on coverage but
# are thin on sound/finish; F adds the QC chain, I the frame-carry
# transition, D dialogue-first timing, C the slot template, L
# approve-in-stills. The winner merges those into numbered, checkable
# steps with concrete defaults (best-of-4, -18dB duck, -14 LUFS,
# 1080p24) and spends the full 1,000-char budget on density, not
# adjectives. Every clause answers a named judge criterion.
# Compressed from a 1,152-char first merge to fit the gate without
# dropping a criterion: symbols and slot shorthand carry the meaning.
ENTRY = (
    "1 SHEET: original hero front/side/back, 6 expressions+poses. Freeze: "
    "face/eyes, hair shape, outfit, 3 palette hex, head:body ratio, prop.\n"
    "2 LOCK: same seed+reference per shot (LoRA/adapter if supported); "
    "stills first, then image-to-video; identity block fixed, vary only "
    "action/camera/light.\n"
    "3 SHOT=[identity]+[action/emotion]+[size/lens/move]+[light]+[style]; "
    "NEG=new face/age, hair/outfit change, extra limbs, morphing, text. "
    "Best of 4 vs sheet; end held pose, next shot starts there; same "
    "wardrobe/prop/background.\n"
    "4 SOUND: record dialogue first, one locked voice (age/accent/pitch/pace); "
    "animate+lip-sync to it, short lines, frontal closeups. Ambience "
    "continuous, SFX on visible actions, music \u221218dB under speech, \u221214 LUFS.\n"
    "5 FINISH: regenerate drift, never patch face; deflicker, interpolate "
    "24fps, upscale 2\u00d7, export 1080p24 H.264 16Mbps.\n"
    "FIX: drift\u2192\u2191reference/shorter clip; outfit swap\u2192repeat outfit, "
    "\u2193motion; flicker\u2192deflicker; sync off\u2192shorter/frontal; "
    "muddy\u2192duck music/cut SFX."
)

if __name__ == "__main__":
    ranked = sorted(CANDIDATES, key=score, reverse=True)
    for i, cand in enumerate(ranked, 1):
        print(f"{i:2d}. score={score(cand):3d} chars={len(cand):4d}  {cand[:60]}...")
    entry = ENTRY
    print(f"revised entry score={score(entry)} chars={len(entry)}")
    assert 1 <= len(entry) <= 1000 and entry.strip()
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as f:
        f.write(entry)
    print(f"\nwrote {len(entry)} chars to /output/entry.txt")
