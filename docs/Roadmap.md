# Pixel Christmas | The Last Wish
**Roadmap v1 • 13 December 2026 • Python desktop experience**

Working title aur game rules proposed hain. Confirmed scope mein cinematic animation, interactive surprises aur playable mini-game ek hi experience ka hissa hain. Pehli release ka target Windows hai.

## 01 / Player ka experience

Ek snowy Christmas night par kamre mein ek chhoti si roshni aati hai. Woh decorations jalati hai, phir tree ke top par star ban jaati hai. Fireplace jalte hi teen gifts dikhte hain. Har gift kholne par star ki ek kiran chamakti hai. Teesri kiran se khidki ke bahar Santa ki sleigh dikhai deti hai aur ek personal letter khulta hai.

**Target duration** — 12 second opening, 2–4 minute relaxed first playthrough aur uske baad unlimited ambient mode. Koi compulsory countdown nahi.

## 02 / Reference video ka breakdown

Uploaded clip 30 seconds ka hai, 478 × 850 portrait, 30 fps. Neeche code editor aur upar bulb, fire aur snow counters recording ka hissa hain. Game mein sirf room dikhega. Timings sampled frames ke hisaab se approximate hain.

| Clip time | Screen par kya dikhta hai | Project mein kaise use karenge |
|---|---|---|
| 0–2.5 s | Dark room, snowy blue window, mantel par pehli lights | Window visible rakho. Spark wreath aur stockings ke paas se chale. |
| 2.5–10.5 s | Spark tree ke base se upar tak lights jalata hai. Counter 88/88 tak pahunchta hai. | Mantel aur tree ke liye ek ordered path par total 88 bulb positions. Har bulb pehle flash kare, phir soft glow par settle ho. |
| 10.5–12 s | White-gold star chamakta hai aur fireplace jalti hai | Firelight ko rug, chair aur wooden floor par dheere se badhao. |
| 12–20 s | Lit room, sleeping striped cat, moving flames aur snow | Yahin se gifts accessible honge. Cat ki breathing, tail aur snow independent loops mein chalte rahenge. |
| 20–30 s | Bulbs aur fire dheere-dheere bujh jaate hain. Window visible rehti hai. | Ye ending sirf Watch Mode mein hogi. Play Mode mein room lit rahega. |

**Art direction** — Left mein stone fireplace, wreath, garland aur stockings. Center mein decorated pine aur gifts. Back-right mein red curtains aur snowy village. Right mein green armchair, throw, side table, mug aur books. Foreground mein patterned red rug aur sleeping tabby. Cold blue window aur amber light ka contrast primary visual cue hai. Original artwork banega. Video ke code panel aur recording texture ko game assets mein include nahi karenge.

## 03 / Modes aur controls

| Mode | Entry aur exit |
|---|---|
| Play | Default launch par intro. Space se skip. 12 s par subtle gift glints aur ek short hint. |
| Watch | Pause menu se 30 s ka uninterrupted loop. Controls aur prompts hide. Esc se previous game state restore. |
| Explore | Gifts kisi bhi order mein kholo. Cat par click se ear twitch, mug se steam heart aur window se extra snowfall. Ye optional details hain. |
| Finale | Teeno gifts complete hote hi star pulse, sleigh pass aur sealed envelope. Letter click ya Enter se open hoga. Close karne par room lit rahega. |

Mouse se select, Tab ya arrow keys se focus, Enter se interact, Esc se back/pause, M se mute aur F11 se fullscreen. Focus outline aur gift symbols color ke bina bhi readable honge. Reduced motion mein spark trail aur star flash ki jagah soft fades honge.

## 04 / Gifts aur game rules

### Gift 1 — Red ribbon • Memory card

Lid bounce ke baad postcard khulega. Front par pixel illustration ya optional local photo. Flip par recipient ke liye ek short memory. Dono sides dekhne par pehli kiran milegi. Photo missing ho to snowy cabin illustration use karo.

### Gift 2 — Green ribbon • Musical clue

Box se music box niklega. Teen ornaments ek short melody ke saath ek-ek karke glow karenge. Last ornament se ek wish reveal hogi. Muted mode mein bhi visual sequence aur text complete honge. Skip button seedha wish dikhayega. Wish reveal par doosri kiran milegi.

### Gift 3 — Gold ribbon • Snowflake Run

Camera window ki taraf move karega. Bahar wahi snowy village ek side-view mini-game mein badlega. Player scarf pehne hue ek original pixel character ko move karega.

- **Goal** — 10 golden snowflakes collect karke village tree par light lagao. Score 0/10 se start hoga.
- **Controls** — A/D ya Left/Right se movement. Space se jump. Mouse users ke liye clickable movement aur jump controls.
- **Level** — Do short connected streets. Pehli street mein 4 easy pickups aur doosri mein 6. Snowbanks ke upar chhote jumps. Koi pit, enemy ya life loss nahi.
- **Recovery** — Missed pickup wapas jaakar collect kar sakte hain. Har pickup ka unique ID hoga. Pause ya room mein lautne par collected IDs save rahenge.
- **Accessibility** — Pause menu mein Assist se auto-jump aur Finish Story se game bypass available hoga. Bypass finale unlock karega aur score ko actual count par rakhega.
- **Reward** — 10/10 par outdoor tree glow karega. Window transition se room mein return aur gold gift ki kiran unlock hogi. Replay se duplicate reward nahi milega.

Kiranein gift ke hisaab se fixed hain. Kisi bhi sequence mein 3 unique rewards par finale chalega. Reopen karne se pehle mile rewards repeat nahi honge.

## 05 / Personal finale

1. Star ki teen kiranein combine hongi. Room ki lights ek gentle wave mein glow karengi.
2. Window ke bahar Santa aur reindeer ki silhouette 4 seconds mein cross karegi. Ek envelope table par land karega.
3. Letter par “Merry Christmas, {name}!” aur custom message dikhega. Text manually advance hoga. Long message pages mein wrap hoga.
4. Read Again, Replay Game, Watch Room aur New Story options available honge. Sirf confirmed New Story se progress reset hogi.

Content file mein recipient, sender, memory, short wish, final letter aur optional photo path rakhenge. Blank name ke liye “Merry Christmas!” fallback. Personal details ke bina demo fully playable hoga.

## 06 / Build plan

Python + Pygame, offline desktop app. Starting canvas 320 × 360 logical pixels, reference ke upper room panel ke kareeb. Windowed preview 640 × 720. Fullscreen par integer scaling aur centered borders se pixels sharp rahenge. First art review mein framing check karenge. Target 60 fps, lower-end machines par 30 fps fallback. Animation elapsed time se chalegi.

| Folder | Responsibility |
|---|---|
| main.py, requirements.txt | Startup, dependencies aur main loop |
| scenes/ | Room, watch loop, gift overlays, village aur finale |
| systems/ | Timeline, lights, particles, audio, input aur saves |
| assets/room, assets/sprites, assets/ui | Room layers, animations, icons aur pixel font |
| assets/audio | Original ya licensed music, ambience aur effects |
| data/ | Bulb coordinates, game map aur editable wishes |
| tests/ | Timeline, pickup, reward aur save regression checks |
| docs/ | Asset sources, controls, setup aur Windows build notes |

Static room layers cache karo. Window mask ke andar hi snow draw karo. Fire aur star ke alag light masks rakho. Spark ka current position aur lit bulb count ek hi clock se nikalo. Intro skip se seedha final lit state set karo. Watch loop ki clock gameplay save ko touch nahi karegi.

Local progress JSON mein opened gift IDs, collected snowflakes, finale status aur preferences store karo. Save user ke writable app-data folder mein rakho. Invalid save par backup preserve karke fresh session offer karo. Network, account ya backend ki zarurat nahi.

## 07 / Asset checklist

| Group | First release assets |
|---|---|
| Room | Dark base, window cutout, village backdrop, mantel, tree, foreground furniture, rug aur light masks |
| Motion | Spark trail, 88 bulb anchors, star halo, fire frames, snow layers, cat breathing aur ear twitch |
| Gifts | 3 distinct closed/open boxes, postcard, ornaments, music box, envelope aur letter |
| Village | Sky, snowy roofs, walkable ground, snowbanks, player idle/run/jump, pickup sparkle aur outdoor tree |
| Finale | Sleigh silhouette, reindeer cycle, landing envelope aur greeting |
| Sound | Soft instrumental loop, bell, fire crackle, gift rustle, pickup chime aur finale cue |

Pehle dark aur fully lit room ke stills compare karenge. Uske baad isi composition ke layers animate karenge. Final audio aur artwork ke source aur usage rights release notes mein record karenge.

## 08 / Milestones aur review points

| Phase | Deliverable | Kab complete maanenge |
|---|---|---|
| 0 • Plan | Roadmap aur reference timings | Scope aur proposed additions documented |
| 1 • Art review | Same room ke dark, half-lit aur warm stills | Teeno frames mein objects aligned aur night-to-warm transition readable |
| 2 • Motion prototype | 30 s Watch loop aur skippable intro | 10.5 s par 88 lights, 12 s par lit room, loop boundary par visible jump nahi |
| 3 • Interaction | Keyboard/mouse focus, gifts, memory aur music box | Har overlay close/reopen ho aur har reward ek baar mile |
| 4 • Game | Window transition, village map, movement aur collectibles | Sabhi 10 reachable, resume aur assist work karein |
| 5 • Finale | Three-ray trigger, Santa aur personal letter | Sabhi 6 gift orders mein finale ek baar auto-play ho |
| 6 • Polish | Sound mix, save recovery, scaling aur accessibility | Mute, reduced motion, fullscreen aur keyboard-only run pass |
| 7 • Release | Source ZIP, Windows build aur README | Clean Windows machine par Python install ke bina build launch aur complete ho |

**Priority** — Sabse pehle room ka look aur light timing. Phir ek gift ka complete flow. Uske baad baaki gifts, game aur finale. Extra levels aur additional costumes ko first release ke baad consider karenge.

## 09 / Final verification

- [ ] Intro skip aur normal intro dono same playable room kholen.
- [ ] Watch Mode se return par gifts aur score unchanged rahen.
- [ ] Window ke bahar snow dikhe aur foreground par leak na ho.
- [ ] 30 aur 60 fps par spark, jumps aur pickup timing consistent ho.
- [ ] Har gift order, duplicate clicks, game bypass aur replay test hon.
- [ ] Restart ke baad partial score aur completed gifts recover hon.
- [ ] Missing photo, audio device aur long message ke saath app usable rahe.
- [ ] 1366 × 768 aur 1920 × 1080 par letter aur controls visible hon.
- [ ] Final ZIP mein source, assets, dependencies, sample wishes aur instructions hon. Local saves aur private test photos exclude hon.

Original planning checklist. For delivery status see Workflow.md and Test-results.txt.
