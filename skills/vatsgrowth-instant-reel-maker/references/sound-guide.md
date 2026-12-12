# Sound guide — Vatsgrowth Instant Reel Maker

Vatsgrowth Skills by Vaibhav Vats · CC BY 4.0

## The rules
1. **One sound, one job.** Each sound marks one thing on screen: a word landing, a price, a message, a tick.
2. **A sound change every 3–5 seconds.** It keeps attention up. A 15-sec Reel gets about 4, a 30-sec about 7–9, a 60-sec about 15. Never two sounds closer than about 1.6 sec, never the same sound twice in a row.
3. **The voice comes first.** With a voiceover, sounds play about 5 dB lower and never cover a spoken word that matters.
4. **Sync to the frame.** The sound starts on the frame where the thing happens (the slam lands, the tick is drawn, the price drops).
5. **Riser + boom only once**, on the biggest reveal of the Reel.
6. **Approve before mixing.** Show the sound table (time · on screen · sound · why) and wait for OK.
7. Every sound is code-made (earshot, MIT, or `scripts/sfx_synth.py`): no copyright issue. Music stays in Instagram unless the brand owns a track.

## The 21 sounds
| Sound | Use it for | Made with |
|---|---|---|
| whoosh | a scene or topic change, a line sliding in, a reveal | earshot `whoosh_fast/crisp` |
| pop | a word, sticker or item appearing | earshot `ui_pop/soft` |
| ding | a good moment, a review, a right answer | earshot `pro_notify/ding_2045` |
| typing | typewriter text, a search being typed | earshot `pro_typing_run/standard` |
| record scratch | "wait, that's wrong": a myth crossed out, strike and replace | sfx_synth `record_scratch` |
| riser + boom | the one big reveal (`"reveal": true` on a line) | earshot `riser/build` + `impact/deep` |
| camera shutter | a photo, proof, a before/after | earshot `shutter/dslr` |
| swipe | a highlight or marker wipe, swiping a card | earshot `swipe/glide` |
| click | a button, a sign switching on | earshot `pro_click/mouse` |
| cash register | a price, an offer, money counting up | sfx_synth `cash_register` |
| error buzz | a wrong choice, a warning, a shake | sfx_synth `error_buzz` |
| success chime | a checklist done, the brand end card | earshot `mallet/up4` |
| heartbeat | tension before a reveal | sfx_synth `heartbeat` |
| tick-tock | a countdown, "time is running out", a small number rolling | sfx_synth `tick_tock` |
| glitch | a glitch text, a sudden switch | earshot `pro_glitch/standard` |
| bubble pop | a playful word, wave letters | earshot `drip/bubble` |
| drum roll | before a ranking or a big number | sfx_synth `drum_roll` |
| crowd "ohh" | a surprising fact (approximation; use rarely) | sfx_synth `crowd_ohh` |
| sub drop | a heavy line landing, a zoom punch, a stamp | earshot `sub_drop/808` |
| notification ping | a chat bubble, a notification | earshot `notify/m2` |
| paper rustle | a checklist, a note, a circled word | earshot `swipe/paper` |

## How the plan is made
`python scripts/render_reel.py reel.json --sfx-plan` lists every moment that could take a sound, keeps the most important ones (a slam, a price, a notification before a plain pop), keeps them apart, fills any gap longer than 5 sec with a whoosh, swipe or pop, prints the table and saves it in reel.json as `sfx_events`. Change any row in the table (or in `sfx_events`) when the user asks; the video uses exactly that list.

Each sound is levelled to the same loudness before the mix, and the finished mix is aimed at −14 LUFS (a Reel with sound effects only measures about −15 to −16.5, since the limiter keeps true peaks under −1 dB).
