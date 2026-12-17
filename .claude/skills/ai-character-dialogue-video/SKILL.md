---
name: ai-character-dialogue-video
description: Plan and produce short vertical (9:16) comedy videos where stylized 3D cartoon characters talk to each other with distinct voices, Pixar-like caricature style, Central Asian / Tajik setting. Use when the user wants AI dialogue sketches, talking cartoon characters, character voices with ElevenLabs, lip-sync, or a recipe like "two characters argue, punchline, reaction". Replies to the user in Tajik unless they write in another language.
---

# AI character dialogue video (Shorts / Reels / TikTok)

Reference format this skill reproduces (analysed from a 13.6 s sample):
- 9:16, 720x1280, 30 fps, about 7 cuts, each shot 1.4-4 s.
- Shot / reverse-shot dialogue: character A close-up, character B close-up, then a wide establishing shot, back to A.
- Punchline is a **visual gag** (e.g. son shown with one giant muscled arm), then 1-2 short reaction inserts.
- Motion is minimal: static camera, blinks, small head moves, lip-sync. That is WHY the characters stay consistent. Do not ask the video model for big actions in dialogue shots.
- Look: stylized 3D caricature (huge eyes, long nose, thin neck, exaggerated proportions), clay/felt skin texture, warm golden-hour light, local interior: ochre plaster walls, blue painted lower wall, wooden ceiling beams, carved wooden door, carpets and kurpacha cushions on the floor.

Sample timeline (transcribed, Iranian colloquial Persian):
| Time | Shot | Audio |
|---|---|---|
| 0.0-1.4 | Son close-up, worried, silent | music/room tone |
| 1.4-3.4 | Father close-up, sad, silent | - |
| 3.4-5.4 | Son close-up | "چی شده آقا جون؟" (What's wrong, dad?) |
| 5.4-9.3 | Wide room, father sitting on kurpacha | "فکر کنم دیگه واقعا وقتشه که زن بگیری" (I think it's really time you got married) |
| 9.3-10.8 | Son full body, one giant muscled arm (visual innuendo) | "چرا؟" (Why?) |
| 10.8-13.6 | Two real-person laughing meme inserts | "ها ها ها" laugh |
Lesson: 4 s of silent close-ups build tension, 3 short lines, the punchline is the image, not the words.

## Workflow (always in this order)

1. **Script first.** 4-8 lines, each line max ~12 words (about 3-4 s of speech). Structure: setup (2-3 lines) -> escalation (1-2) -> punchline (visual or verbal) -> reaction. Write lines in Tajik as the user speaks; keep a Persian-script copy if a TTS voice needs it.
2. **Character sheets.** One sheet per character: full body front, 3/4, side, plus 6-12 expressions. If the user already has one, crop each panel into its own image; never feed a whole grid to a video model.
3. **Locked descriptor block** per character (English, copied unchanged into every prompt). Template below.
4. **Start frames.** For every shot, make a still with an image-edit model (Nano Banana / GPT Image / Flux Kontext), passing the character sheet panel as reference. Keep the same set, light and lens for all shots of one scene.
5. **Voices** (see "Voices"). Generate audio per line BEFORE animating, so the clip length matches the line.
6. **Animate.** Dialogue shots: lip-sync model (start frame + line audio). Non-speaking shots: image-to-video with a motion-only prompt.
7. **Edit.** Cut on every line change, 1.5-3 s per shot, no transitions, captions burned in (big, centred lower third), light room tone or music bed under everything so there is no dead silence.

## Prompt templates

Character descriptor (fill in, then never change wording):
```
stylized 3D animated caricature, clay-like skin texture, [age] [build] man,
[eyes], [nose], [hair], [facial hair], wearing [top], [bottom], [shoes],
[accessories], Pixar-style exaggerated proportions
```

Set descriptor (one per location):
```
traditional Tajik village house interior, ochre plaster walls with blue painted
lower half, dark wooden ceiling beams, carved wooden door, red patterned carpet
and kurpacha floor cushions, small wooden window, warm golden-hour sunlight
```

Start frame (image edit, reference attached):
```
Place this exact character in: [set descriptor]. [framing: close-up / medium /
wide], [pose], facing camera, expression: [emotion]. Keep face, glasses, hat,
clothes identical to the reference. Same 3D clay style. Vertical 9:16.
```

Dialogue shot (lip-sync / image-to-video):
```
The character speaks to someone just off-camera left, small natural head
movements, blinks, eyebrows react to the words, subtle and restrained motion.
Static camera. Keep identity unchanged.
```

Reaction / gag shot:
```
[one action only], [camera: static | slow push-in], comedic timing, exaggerated
cartoon expression, subtle secondary motion, 3-5 seconds.
```

Rules: one action per clip; 4-8 s; no appearance words in motion prompts when a start frame is given; say "subtle, restrained" for talking heads; English prompts.

## Voices (ElevenLabs)

Facts to respect:
- Tajik is not a reliable TTS language. Persian (fa) voices exist but sound Iranian, not Tajik. Russian voices read Cyrillic Tajik with a wrong accent.
- Best Tajik result: **Speech-to-Speech (Voice Changer)**. The user records each line in their own voice with the acting they want; ElevenLabs converts it to the character voice. Pronunciation, accent and comic timing stay Tajik.
- Second option: **Voice Design** to create one unique voice per character from a text description, then use it in Voice Changer.
- Third option (Pro plan): **Professional Voice Clone** of a real Tajik speaker who consents, for a recurring channel voice.

Per character keep a voice card:
```
Character: [name]
Voice id: [from creative_list_voices or user, never invented]
Description for Voice Design: [age, pitch, texture, tempo, attitude]
Settings: stability 30-45 (more emotion), similarity 75+, style 20-40
```

Example voice descriptions:
- Old father: "elderly Central Asian man, 75, slow, hoarse and raspy, tired, sighs between phrases, low energy, gentle but grumpy".
- Skinny young son: "young man, 22, slightly nasal, higher pitch, fast and nervous, whiny, voice cracks when excited".
- Mother: "middle-aged woman, loud, sharp, fast, scolding but warm".

Library voices that can be used as base timbres in Voice Changer (check they still exist with creative_list_voices before use):
- Old, tired, raspy: "Edmund - Tired Old Man" `o3G3wOQ1hQ513RtGHo6Z`
- Grumpy small cartoon man: "Wendell - Grizzley troll character" `m2FyY53BxwLLDu7VNDFb`
- Persian young male (TTS in Persian script): "Bardia" `HK9tza8tUQIeuBhqxjjw`
- Persian deep mature male: "Behdad" `VRh7JKjRinXloWyY9m6H`

Always: one distinct voice per character, never reuse a voice across two characters in the same video. Generations spend credits: quote and get a yes before generating.

## Reaction inserts and rights

The sample ends with clips of real people laughing (meme footage). Do not suggest copying other creators' footage, characters or watermarked videos. Offer instead: a generated reaction shot of one of the user's own characters, or a licensed/stock reaction clip.

## Checklist before delivering

- [ ] Every character has a locked descriptor and a voice card.
- [ ] Each shot <= 4 s, one action, start frame from the sheet.
- [ ] Lines fit their shots (about 2.5 words per second).
- [ ] Punchline lands in the last 3-4 s.
- [ ] Captions readable on a phone, nothing in the bottom 15 % (platform UI).
- [ ] No third-party watermarks or footage.
