# GUIDE.md: the method every reel follows (the owner, 2026-12-11: "use this reel making guide. it's way better ... but keep our current upload structure and what those reels are supposed to portray as well as the 4 trials reels thing")

Read this after KIT.md and before FORMULA.md. The guide below is the owner's, word for word. It is applied to Meme Street's
three reels with the following overrides; where an override and the guide differ, the override wins, and FORMULA.md says
what the reel is about.

## Overrides for Meme Street (they win over the guide)

1. **What the reel portrays and when it posts stay as they are.** 09:00 the story of yesterday's mystery-chart stock,
   16:00 one complex market structure made easy, 23:30 today's traders (FORMULA.md). Five openings (`hooks`) for 09:00 and
   16:00: hooks[0] goes on the main channel, the other four are Trial Reels. Every hook is a valid frame 0 under the guide.
2. **Topic and title (guide section 2).** The topic is fixed by FORMULA.md. Still write the title as the QUESTION, 60
   characters or fewer, with the subject named in the first 3 words ("Why did Schlumberger fall while oil rose?").
3. **The ending (guide THE LOOP RULE).** The ask stays: the voice says "Today's mystery chart is live now. Link in bio",
   and "memestreet.net" with "LINK IN BIO" shows in the caption band only (the top band, on black, never on an object) over
   the final shot. Then ONE last short line loops back into the hook, and the final shot returns exactly to the opening
   camera pose and object state. No end card, no fade-out.
4. **Sound (guide section 8).** The owner, 2026-12-06: "NO reels should have silly sound effects or dumb ai generated
   music". Put a soft sound on the visual events that matter, but only the kinds `tick click thud` (12 at most). Never a
   whoosh, pop, swish, ding or bell. Music: one real-instrument track from the formula's list, quiet under the voice.
5. **Voice (guide section 4).** The narrator is the pipeline's own voice; you write the words. Write numbers as figures in
   "say" (the voice reads them as words). Sentences of 12 words or fewer, 3 to 4 words a second.
6. **Captions (guide section 7).** Meme Street's own captions, `KIT.msCaptions` (the owner: "make the text captions more
   unique to my style"), in the top band on black, never over an object. Labels and the one huge number follow the guide.
7. **Stay dark (guide rule 4).** No white stage, no white sections. The robot measures it: mean brightness 0.35 at most,
   8% near-white pixels at most, every frame.
8. **The 9:00 story's scenes** are hero dioramas on pure black (a factory, a store, a boardroom table, a trading floor, each
   built as one product-shot object filling 45-65% of the frame height), the camera gliding from one to the next. Faceless
   stylised people may stand in them for scale and action.
9. **Not done here:** the guide's sections 10 and 11 (the channel's numbers are read by `lab.py compare` and learn.py), and
   the external demand check (the formula's subject is fixed). Physics engines and NASA imagery are not in the kit.

The robot checks automatically, on top of its own checks: text over an object, the stage emptying, hard cuts and jerks,
frozen stretches, brightness, and the loop (the last frame against frame 0, outside the caption band).

---------------------------------------------------------------------------------------------------------------------------

You are making a vertical short video (YouTube Short / Instagram Reel / TikTok, 9:16, 1080x1920, 30-60 fps) that is meant
to reach 100k-1M views. Follow this method exactly, step by step, and do not skip a gate. Where a rule has a number, measure
it; don't eyeball it. If a check fails, fix the scene; never loosen the threshold.

---------------------------------------------------------------------------------------------------------------------------
## 0. Why the reels that work get millions of views (the whole method in one line)

**A question the viewer needs answered, shown so clearly and smoothly that every second pays off visually, told by a voice
that sounds like a real person, with something new happening on almost every word.**

Every rule below serves one of four viewer decisions:
1. **Stop scrolling** (0-1 s): the first frame is already moving and already asks the question.
2. **Stay** (1-5 s): the "wrong guess" or the stakes make them need the answer.
3. **Keep watching** (every beat): something new on screen every 1-3 s, never a dead second.
4. **Rewatch / share / comment** (the end): a twist plus a seamless loop back to the start.

Copy the proven CRAFT of top exemplar reels 1:1 (shot rhythm, caption system, lighting, staging, numbers, SFX, structure).
Never copy anyone's footage, models, script text or music: same recipe, your own topic.

---------------------------------------------------------------------------------------------------------------------------
## 1. The non-negotiable rules (judge every reel on these FIRST)

1. **Smooth.** Every camera move is eased in and out (power2/expo curves, never linear). There are NO hard cuts: the camera
   glides from shot to shot (0.5-0.8 s eased travel) or soft-dissolves / match-moves. Nothing jerks, pops, flickers, drifts,
   teleports, or freezes. Fewer moves done perfectly beat more moves.
2. **Clear.** You can see exactly what is going on, down to the fine details.
   - ONE subject per shot. The hero object fills 45-65 % of frame height, centred, sharp. Never below 35 %.
   - Pure black background. No gradients, textures, busy floors or props behind the hero. Anything not being explained is
     out of frame, or ghosted to 15 % or less if it gives context.
   - Product-shot lighting: a bright crisp key light plus a rim light separating the hero from the black. No murky shots and
     no glare blowing out detail.
   - The camera ARRIVES on a part at least 1.5 s before the narration names it, then HOLDS still until the sentence ends.
     It moves only during pauses. Never move while a label is on screen.
3. **No text over any object, ever.** Captions, labels and numbers sit only on empty background. Check it automatically:
   compute every visible object's screen box per frame and fail any frame where a text box intersects one.
4. **Stay dark.** No white sections and no white flashes. Cap brightness per frame (mean luminance ≤ 0.35, ≤ 8 % of pixels
   near-white). Roll highlights off so whites top out around 0.85.
5. **Human voice, zero glitches.** It must sound like an energetic human Shorts narrator: stressed keywords, rising hooks,
   varied pitch and pace. No clicks, pops or cut-off syllables at splices, no robotic or random pauses, steady loudness.
6. **No fake-looking effects.** No glowing motes, floating dust, bokeh specks or "firefly" particles. Physical particles
   (steam, sparks, water, smoke) are fine.
7. **Inside views must be unambiguous.** Open the case step by step (the cover lifts off), then show ONE internal part at a
   time: that part lit and labelled, everything else dimmed to ~20 %, and the path (light, current, air, force) animated
   on top. Pull back to the whole object between internal shots so the viewer always knows where they are. Never zoom into
   something that blocks the view; use an automatic x-ray of whatever is in front.

---------------------------------------------------------------------------------------------------------------------------
## 2. Step 1: topic and title (this decides whether anyone sees it)

- **Pick a question a normal person has wondered about but can't answer.** The best topics are fascinating and genuinely hard
  to understand, explained in simple digestible steps, so the viewer gets invested. Examples:
  - Hard everyday tech: noise cancelling, GPS + relativity, touchscreens, MRI, jet engines, lithium batteries, CPUs,
    microwaves, QR code error correction, induction hobs.
  - How a real feat or clever trick WORKED, told as a story: "How did 22 orphans save millions of lives?" (smallpox vaccine),
    the Apollo 13 air fix, Enigma, Roman concrete, Panama Canal locks.
  - Space / scale what-ifs about famous objects, where the answer is a number: "How many Earths fit inside the Sun?"
  - Avoid simple gadgets whose answer is obvious.
- **Title = the question**, 60 characters or fewer, with the object named in the first 3 words. A paradox works best ("Why pay
  to keep your future killer alive?"). Our data: question or scale titles got 1,000-1,250 views in 24 h, while
  "Subject: fact" titles got 12-170. Never "X: the Y that Z".
- **Demand check.** Find a similar Short elsewhere with ≥ 100k views. If none exists, pick another topic.
- **Outlier mining.** Each week, list other channels' Shorts in your niche that beat their own channel's median by 5x or more
  in the last 14 days. Make variations of those topics.
- **Thumbnail / first frame:** the object mid-action.

---------------------------------------------------------------------------------------------------------------------------
## 3. Step 2: beat sheet (write it before any script line)

| Beat | Time (for 30-60 s) | Job |
|---|---|---|
| 01 HOOK | 0-3 s | The question, with the object already moving on frame 1. No logo, no intro, no black frame. |
| 02 WRONG GUESS / PROBLEM | 3-10 s | What people assume ("it bends the staple"). This sets up the twist. |
| 03 SHIFT | 10-16 s | "It doesn't X. It just Y." The one-sentence answer. |
| 04 PROOF / PARTS | 16-45 s | Part by part. Each part = one close shot + one visible action + one result. One huge counting number once. |
| 05 PAYOFF / TWIST | last 8-12 s | An edge case or surprise ("so that's why it goes off when you make toast..."), then the line that loops into the hook. |

Length: 30-60 s for technology topics, 25-35 s for space/scale topics. Aim for a new shot every 1-3 s, and never hold one
framing longer than 4 s, except while a named part is being explained.

### THE LOOP RULE (makes people rewatch without noticing)
- The LAST shot IS the FIRST shot: same framing, object state and camera pose. The camera move ends exactly on the opening
  pose, so the jump back to frame 1 is invisible. No fade-out, no end card, no "follow for more", no "Next:" teaser.
- The LAST sentence flows straight into the FIRST. Write the hook as the second half of a thought the ending starts, e.g.
  ending "...and that's exactly why" → opening "a smoke alarm screams before you smell anything." Read the last and first
  lines aloud as one sentence; it must sound natural.
- The audio loops too. The music bed ends on the bar it starts on, there is no reverb tail, and the last word lands on the
  final frame.
- Check: put frame 0 and the last frame side by side (they must match), then play the last 3 s and the first 3 s back to back.

---------------------------------------------------------------------------------------------------------------------------
## 4. Step 3: script written for the ear

- 3-4 spoken words per second. Each sentence has 12 words or fewer.
- Use contractions, "you" and questions. Stress one keyword per sentence and mark it, because it becomes the highlighted
  caption word.
- Explain the hard thing as ONE chain of simple steps, one idea per shot, with one concrete analogy.
- Give an original take: a surprising angle, comparison or "why it matters" line that is yours. Keep a list of sources.
- Read it aloud. If it sounds like a textbook, rewrite it.

**Voice production.** We use an expressive open-source TTS (Chatterbox, MIT licence) cloned from a clean narrator reference
clip, with exaggeration 0.75 and cfg_weight 0.4. Generate one sentence at a time and cache it. Transcribe each take with
Whisper and retake it if the word error rate is high. Get word timings from faster-whisper. Join sentences with 10 ms fades.
Then run a glitch gate (splice clicks, spikes, dead silences, pace histogram). Spell numbers as words in the script
("three hundred", not "300"), because TTS stumbles on digits. Use only voice weights whose licence allows a monetised channel.

---------------------------------------------------------------------------------------------------------------------------
## 5. Step 4: scene plan with DENSITY targets (the "never boring" engine)

Write a table with one row per scene (2-4 s each). Columns: explained part, shot type, camera move, key animations,
distinct moves, components moving, SFX. Every scene must meet these minimums (measured from top exemplar reels):

| What | Required |
|---|---|
| Key animations (one component acts → another answers → a readable result) | ≥ 3 per scene and ≥ 1 per 0.75 s |
| Different kinds of move (never the same one twice in a scene) | ≥ 4 per scene and ≥ 1 per 0.6 s |
| Visual actions per spoken word (part moves, label appears, number ticks, light changes, SFX) | ≥ 2 on every word, 2.5 average |
| Components working together in the scene | ≥ 12 |
| Scenes with real 3D (modelled objects, not flat 2D cards) | ≥ 50 % (mechanism topics: 100 %) |
| New camera angle | almost every phrase (one eased move), never a drifting camera on a label |

Exception: a beat that NAMES a part may hold the camera still, but that part must still do its job on screen (at least
1 key animation).

**Busy hero, calm frame.** The density lives INSIDE the hero object (its parts moving), not in clutter around it. The
clarity rules always win over density.

Framing language, the same every reel: wide establishing shot → close on a part → close on the next part → back to wide.

**Impact frames:** add 2-4 per reel on the key moments (button press, the thing fires, the number lands, a part clicks in).
Each is a 2-4 frame eased punch-in (ease over at least 4 frames) plus an SFX hit and at most a subtle glow, then it settles.
Never use a white flash.

---------------------------------------------------------------------------------------------------------------------------
## 6. Step 5: realism (what makes it look real instead of "AI slop")

- Model every component from a reference photo of the real object: proportions, seams, screws, vents, labels. Never guess
  shapes.
- Use PBR materials (metal and plastic with real roughness), soft contact shadows, a studio HDRI and a rim light. Avoid
  flat, saturated colour fills.
- Give motion weight. Use eased curves only, with overshoot when something snaps into place. Anything that falls or
  collides uses real physics (rapier/cannon-style), so it bumps, rolls and settles.
- Faceless stylised hands or people may appear for scale and action, such as a finger pressing a button or someone walking
  through.
- Make invisible physics visible: field lines, vibration shown as shimmer, sound shown as rings, current shown as a moving
  glow along the path.
- Space topics: real NASA imagery and textures (public domain) on lit spheres against black. Make it move from frame 1, show
  something new every 1-2 s, and use counting/placing objects and pull-back reveals as the density.

---------------------------------------------------------------------------------------------------------------------------
## 7. Step 6: captions, labels, numbers

- **Captions:** one small sentence-case line near the top (about y = 0.17 of the height, ~44 px at 1080 wide) on an opaque
  black band. Words appear AS THEY ARE SPOKEN: words already said are grey, the newest word is white, and the keyword sits on
  a pale-blue pill. Show 1-4 words at a time, and never fewer than 4 words in a caption group (merge short ones).
- **Labels:** at most 2 on screen. They are tiny thin capitals ("COIL", "HOUSING") with a hairline to the part, placed beside
  it, never on it.
- **Numbers:** one huge white numeral per reel, mid-frame on empty space, that COUNTS UP to its value ("58,000"). Put a tiny
  unit and a source line under it.

---------------------------------------------------------------------------------------------------------------------------
## 8. Step 7: sound

- Put an SFX on EVERY visual event: a pop when something appears, a whoosh when it moves, a click or clunk on contact, a tick
  on counters, a hit on impact frames. Generate cues automatically from the animation events, then add hand-placed scene
  cues.
- Use CC0 sounds only (e.g. Openverse with licence = cc0). Never use NC/ND-licensed assets.
- Add a quiet music bed, ducked under the voice, that loops on the same bar.

---------------------------------------------------------------------------------------------------------------------------
## 9. Step 8: frame-by-frame check BEFORE upload (everything must pass)

1. Render a still at every scene and compare it side by side with the exemplar reel's frames. Fix the look before any full
   render.
2. Run a full render, then the automated checks:
   - **view check:** the hero is in frame, large enough, and nothing blocks it (auto x-ray of whatever is in front);
   - **layout check:** no text box intersects any visible object box in any frame;
   - **narration check:** the camera has settled on each part ≥ 1.5 s before it is named, and there are no hard cuts
     (detect big frame-to-frame jumps outside planned glides);
   - **audio QA:** Whisper transcript vs script (word error rate after normalising numbers), splice clicks, spikes,
     silences, pace;
   - **motion check:** no jerks, no frozen frames, no teleports;
   - **flash / brightness check:** mean luminance ≤ 0.35, near-white pixels ≤ 8 %, no flashes except whitelisted impact
     frames;
   - **loop check:** first frame matches the last frame, and the last sentence flows into the first.
3. Watch the first 3 s and the last 5 s at full resolution with sound.
4. Run the density gate on the plan (Section 5 table).

---------------------------------------------------------------------------------------------------------------------------
## 10. Step 9: monetisation gate (YouTube "inauthentic content" policy)

YouTube won't monetise AI-made content built from generic templates that look mass-produced without the creator's own
insight. Reviewers judge the whole CHANNEL. So:
- Every reel tells its own story: a different question, structure and payoff each time, never the same template with a
  swapped noun.
- Every reel carries an original take, with sources listed in the description.
- Vary titles and first frames across the channel grid (never 10x "Why does X...?" in a row).
- A recurring identity is good (the same voice, look and colours). Copy-paste is not. Make fewer, distinct reels instead of
  more of the same.
- Disclose AI use honestly in the description. Comment replies sound human but never claim to be a person.

---------------------------------------------------------------------------------------------------------------------------
## 11. Step 10: learn from every post (daily loop)

- 24 h and 72 h after each post, record views, average view duration, first-3-second retention and likes.
- Every morning write a short brief per channel: the top 3 and bottom 3 reels of the last 72 h with the likely reason (topic,
  title, first 3 s), plus the next 3 topics to make (variations of whatever popped, plus niche outliers).
- Double down on any breakout topic. Write every lesson into this guide, with the date, so the method keeps improving.
- Posting cadence: as many as you can at full quality (up to ~10/day on a channel that's working). Quality beats volume;
  never post anything that fails a gate.

---------------------------------------------------------------------------------------------------------------------------
## 12. Our two channel recipes (reference)

**How Things Work** (technology and history mechanisms)
- 3D modelled object on pure black, a realistic product-render look, and the Section 7 captions.
- Structure: question hook naming the object → "it doesn't X, it just Y" reveal → parts one at a time, each with a close
  insert → the full event in context → a twist or edge case → a loop line back to the hook.
- 45-60 s, voice as in Section 4.

**Orbit Notes** (space scale / what-if)
- Real NASA imagery on black, moving from frame 1, with something new every 1-2 s plus SFX.
- 25-35 s, built around one scale/what-if question about a famous object (Sun, Earth, Jupiter, black holes) whose answer is a
  number that counts up. Use pull-back reveals and objects placed or counted on screen.
- Same loop rule, same voice.

---------------------------------------------------------------------------------------------------------------------------
## 13. How to work (for Claude)

1. For a new reel, write in this order: title → beat sheet → script → scene plan with the density table → loop check on
   paper. Only then build.
2. Show a stills sheet before the full render. Then show the render with every automated check result.
3. Never weaken a check to pass. Fix the scene, model, framing or script.
4. Keep a running "taste log" of every piece of feedback, quoted verbatim with its date, and turn each one into a measurable
   rule in this guide.
