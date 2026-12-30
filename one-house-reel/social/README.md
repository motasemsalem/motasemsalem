# One House social: Facebook page + Instagram

Everything the page posts lives here:

| File | What it is |
|---|---|
| `posts.py` | Every post in publishing order: its id, image or video file, and caption |
| `calendar.json` | When each post goes out, and its Facebook / Instagram ids once posted |
| `publish.py` | Posts, schedules, reads comments, replies, and pulls the numbers |

The images come from Remotion stills (`src/posts/Finishing.tsx`, rendered into `renders/finishing-posts/` and `renders/unit-posts/`).

```console
cd one-house-reel
python3 social/publish.py status
python3 social/publish.py plan --start 2026-12-01   # dates new posts in posts.py: photo posts every other day at 14:00, videos daily at 21:00
python3 social/publish.py respace --start 2026-12-01  # moves the photo posts not out yet onto those slots
python3 social/publish.py run                       # posts what is due on Instagram, schedules Facebook 4 weeks ahead
python3 social/publish.py inbox                     # unanswered comments from the last 7 days
python3 social/publish.py reply <comment id> "<text>" [--ig]
python3 social/publish.py report
```

**Token:**
- `META_PAGE_TOKEN` comes from the environment's settings. It is never written to the repo, a log or a commit.
- Page: One House (`111210318028466`). Instagram: `@onehouse_eg` (`17841456046087917`).
- Facebook holds scheduled posts itself, so they go out on time with no session running. Instagram has no scheduling in the API, so `run` posts it when the time comes.

## Cadence

**One video every day at 21:00 Cairo, and one photo post every other day at 14:00** (the owner asked for fewer posts and a daily video on 30 Dec 2026; the videos reach 10 to 100 times more people). The content runs (Sunday and Wednesday) write new photo posts only when fewer than 8 days of them are queued, and report how many days of video are left, because the next videos are made with the owner in the session.

## House style

The page should read like a big, confident brand. Never like a hard sell.

- One idea per post, and **a new idea every time**. Before writing, read every caption in `posts.py` and don't repeat an idea, an angle or a headline already used.
- **Every post stands on its own.** Most people seeing it have never seen another One House post. So each post says what we do and what to do next (the closing line or the footer), and never leans on another post: no «زي ما قلنا», «الجزء التاني», «كمان».
- Short lines, plain Egyptian Arabic, and concrete facts over adjectives.
- No hype words (خطير، نار، مبيخلصش), no strings of emojis, no "اكتب كلمة كذا".
- At most one question per post, and not on every post. Three or four hashtags, always starting with `#ون_هاوس`.
- **Reach.** The page has ~5,800 followers but organic reach is tiny, so:
  - Reels are what Facebook and Instagram show to non-followers. Keep at least one reel every two days, and more when there is footage.
  - The first line of a caption is the hook: a concrete problem or number the reader recognises («السقف بينشّع؟»), never the brand name.
  - Posts people save (checklists, «قبل ما…» tips) travel furthest. Keep one of those every few days.
  - On Instagram, add three local tags after the brand tags: `#تشطيبات_القاهرة #مقاولات_مصر #التجمع_الخامس`.
  - Every caption ends with what to do next: message the page for a free inspection.
- The two lines of business alternate:
  - Structure (المسلّح والصبّات: foundations, columns, slabs, concrete), on real site photos (`SPOSTS`, `renders/structure-posts/`).
  - Finishing and renovation, on photos (`renders/finishing-posts/`).
  - Both close on «احجز معاينتك المجانية».
- Product offers (bathroom sets and units) are back on: the owner's own offer images may carry their prices and «ضمان مدى الحياة» as he made them, but the caption never mentions a price or a warranty.
- **Weekly mix (from 25 Dec 2026; the owner asked for variety and fewer single images).** Out of every 14 photo posts:
  - 3 carousels (`CPOSTS` in `src/posts/Carousel.tsx`, stills `car-<id>-<n>` → `renders/carousels/<id>-<n>.png`): a process in 4–6 steps, cover + steps + end slide. A step either shows a layers cross-section (`layers`) or its own photo.
  - 4 trendy posts (`TPOSTS` in `src/posts/Trendy.tsx`, stills `tr-<id>` → `renders/trendy-posts/<id>.png`), one of each look: chat (a funny site chat), tweet (a phrase everyone has heard), pov, myth. Light and close to people, but the fact line is always correct.
  - 4 editorial engineer posts (`EPOSTS`, below).
  - 2 product-offer posts, from the owner's offer images in `social/offers/` when he sends new ones; otherwise an extra editorial or trendy post.
  - At least 1 reel when the owner sends recordings.
  - Never two posts of the same kind in a row. New entries go in `MIX` at the end of `social/posts.py`; a carousel uses `"files": [...]` (a Facebook album and an Instagram carousel), everything else `"file"`.
- **Editorial posts use the "engineer's eye" looks in `src/posts/Editorial.tsx` (spec, measure, report, bignum, cutout) and follow `social/BRAND.md`.** Older posts keep their look.
- Images keep the shared frame from `src/posts/Finishing.tsx`: full-bleed photo, logo, gold rule, footer. Most posts now use one of the looks in `src/posts/Studio.tsx` (diagonal, circle, type, facts, panel, card, frame), chosen per post in `LOOKS` in `src/posts/Finishing.tsx`. Give every new post a look there, and never the same look as the post right before it.
- Canva (connected) is for layout ideas only: look at its designs for structure and graphic touches, then build the post here. Never post a Canva-generated image, and never use its AI pictures: every photo is a real one (Pexels / Pixabay or the owner's own).
- Every post is designed as a post. Never use a frame or a drawing from one of the videos: on its own it explains nothing.
- **It should look like Egypt.** Clips and photos come from places that could pass for New Cairo or a desert city: dry, sandy ground, beige and white concrete, strong sun, palm trees at most. People should look Egyptian or Arab. So never use lush green fields, tropical or jungle trees, snow, European or East Asian streets, or crews and clients who clearly don't look Egyptian. Search for footage with terms like "desert construction", "Middle East construction", "Dubai", "Cairo", "Arab engineer", "Arab family", and look at a frame of every clip before using it.
- **Every video is unique.** A clip appears in one video only: add new clips to `scripts/finishing_media.py` under the reel's own prefix, and run `python3 scripts/check-media.py` (it fails on any shared clip) before rendering. Each voiced reel also gets its own signature graphic (`src/reels/signatures.tsx`: scan, stamp, depth, stages, chat); a new reel gets a new one rather than a repeat.

**Marketing skills.** `.claude/skills/` has `ads`, `ad-creative`, `social`, `copywriting` and `marketing-psychology`. Use them for hooks, copy, ad strategy and targeting. `banner-design`, `design`, `brand` and `ffmpeg` cover layout, sizes, the brand look and video cuts; never run the AI image scripts in `design/scripts` (logo, cip, icon). Where they conflict with this file (warranties, testimonials, prices, phone numbers, AI images, voice API calls), this file wins.

**Never in a post or a reply:**
- Warranties or guarantees.
- Payment in instalments.
- Maintenance after handover.
- Client testimonials or made-up reviews.
- Phone or WhatsApp numbers (in a post or a public comment reply; private messages may carry them, see below).
- Prices. Offers change; prices go by message.
- Anything about competitors.

## Replying to comments and messages

Every interested person gets an answer fast, so no lead goes cold. The replies run (three times a day: 12:00, 17:00 and 22:00 Cairo) does this:

**Comments** (`inbox`), in short, warm Egyptian Arabic, one or two sentences, from "ون هاوس", one emoji at most:
- Interest of any kind (a question about price, size, area, a visit, «بكام», «مهتم», «تفاصيل»):
  1. A public reply under the comment: «أهلاً بيك 🙏 بعتنالك رسالة بكل التفاصيل» (`reply`). Never name the app (no «ماسنجر», «دايركت» or «الخاص»): just «رسالة».
  2. Then a private message to the commenter (`dm`, the same comment id), opening the conversation: a greeting, one line on what we do, and the intake questions below.
- Compliments: a short thank-you, no message.
- A complaint or an angry comment: don't argue, don't promise anything. Apologise publicly and say «بعتنالك رسالة» (no app name), send a `dm` asking what happened, and tell the owner (push notification quoting the comment).
- Spam, ads, links or abuse: don't reply.
- Anything you are unsure about: don't reply, and list it for the owner.

**Messenger and Instagram messages** (`messages`, then `send <to> "<text>"`, add `--ig` for Instagram):
- Reply to every chat where the customer wrote last, reading the thread first so the reply follows it.
- If `owner_recent` is true, the owner is talking to them right now: don't reply, leave it to him.
- First reply in a chat: welcome them and ask the intake questions, all in one message:
  «أهلاً بيك في ون هاوس 🙏 علشان نرتّبلك معاينة مجانية مع مهندس، قولنا: المنطقة فين؟ شقة ولا فيلا ولا أرض؟ المساحة تقريباً؟ ومحتاج إيه بالظبط (تشطيب، تجديد، مقاولات)؟ ولو تحب سيبلنا رقم نتواصل معاك عليه.»
- Not a customer: someone offering their own work (a craftsman, subcontractor or supplier: «أنا مقاول رخام», «عندي فريق نقاشة», «بدوّر على شغل») or asking for a job. Send one reply and stop: «أهلاً بيك 🙏 ابعتلنا صور من شغلك ونوع الشغل والمنطقة، وهنحتفظ بيهم ونتواصل معاك لما يكون فيه شغل مناسب.» Don't ask the intake questions, don't give the company numbers, don't reply again in that chat unless they ask about a project of their own. List them for the owner under «موردين وصنايعية» (name, trade, area, number), separate from the leads.
- Someone who looks like they are checking on us rather than buying (asks only for prices, suppliers, materials brands or how we work, with no place, size or project after two replies): don't give prices, names of suppliers or internal details. Answer only from the company facts below, and keep asking about their own project. Never accuse anyone.
- Later replies: answer what they asked from what this README says we do (services, the free inspection, how the work goes: معاينة، عرض سعر بالبند، تصميم 3D، متابعة بالصور), and keep collecting the intake answers.
- Prices, sizes, dates, availability and anything about the bathroom units: never give a number or a promise. Say the engineer will send the details shortly («المهندس هيتواصل معاك بالتفاصيل في أقرب وقت»), and tell the owner.
- Once they leave a phone number or ask for a visit, tell the owner straight away with everything collected (name, area, type, size, what they need, number).
- Company facts to answer with:
  - We work all over Egypt, not only Cairo.
  - The engineer's free inspection is within 48 hours of booking.
  - Office location (send only when they ask where we are or want to visit): https://maps.app.goo.gl/5soZunP5r9jRPXgFA
  - Company numbers: 01062606098 and 01065846500. Give them only in a private message, when the customer asks how to call us, asks for a number, or wants to talk to someone now. Never in a post or a public comment reply.
- Never argue, never send any other link, never make up a fact.

**Telling the owner:** one push notification per run, at the top of the summary, listing each new lead (name, platform, what they want, any number they left) and each complaint. Don't repeat a lead already reported unless they wrote something new.

## Scheduled runs

Scheduled tasks clone this repository on branch `claude/company-motion-graphics-video-fp6kq7`, work in `one-house-reel/`, and commit `social/calendar.json` (and any new posts) back to that branch. Messages to the owner are in Egyptian Arabic.

**Daily run (several times a day):**
- `python3 social/publish.py sync`, then `python3 social/publish.py run`: publishes what is due, and re-queues anything that dropped out of Facebook's queue.
- Comments and messages are handled by the replies run, per "Replying to comments and messages" above.
- Commit and push `social/calendar.json` if it changed.
- Stay silent unless something failed or needs the owner.

**Weekly run (Sunday morning):**
1. Run `python3 social/publish.py report` and write the week's numbers into a short report for the owner. Include what worked best and what you will do differently.
2. Keep at least two weeks of posts queued:
   - Write new posts into `MIX` in `posts.py` following the weekly mix above, alternating structure and finishing.
   - Build the images in `Carousel.tsx`, `Trendy.tsx` or `Editorial.tsx`, and render them with `npx remotion still`. Make a contact sheet of each carousel and check every slide.
   - Photos: the posts' own photos come from Pixabay (`scripts/prepare-post-photos.py`, needs `PIXABAY_KEY`). Without that key, use Pexels: find photos with a web fetch of `https://www.pexels.com/search/<query>/?orientation=portrait`, then download `https://images.pexels.com/photos/<id>/pexels-photo-<id>.jpeg` into `public/post-photos/` and add it to `src/posts/photos.json`. Credit new photos in `CREDITS.md`. New stock photos are fine (Pexels or Pixabay), but never commit an API key.
   - Look at each render before queuing it.
3. Run `plan` and `run`, then commit and push.
4. Never create or activate paid ads, and never spend money. The paid campaign drafts stay drafts until the owner says «انشر» for them.

## Voiceover (ElevenLabs)

**The owner connected ElevenLabs (23 Dec 2026), so generate voiceovers through the ElevenLabs connector** (`creative_generate_speech`, model `eleven_v4`, voice «Mostafa – Bold and Spirited» `QvNF0qyyt1Tuy1YAmnzH`, `generations_count` 1), not with the API keys: those are free accounts, which can't use library voices over the API. A 20 s script costs about 215 of the 10,000 monthly credits. Generate once, when the script is final, then transcribe the file to check it. If the connector isn't available, write the script in `social/voice/<name>.txt` and ask the owner for the file.


`social/voice.py` makes the reels' narration. The voice is «Mostafa – Bold and Spirited» on model `eleven_v4`, the voice of the finishing reel. The keys are `ELEVENLABS_API_KEY`, `ELEVENLABS_API_KEY2` and onwards in the environment. When one key runs out, the next one is used.

Credits are limited, so a voiceover is generated **once, when the script is final**:

1. Write the script in `social/voice/<name>.txt`, one sentence per line. Get it right first: read it aloud in your head as an Egyptian announcer would say it, and keep it short.
2. Add diacritics only where Egyptian pronunciation is at risk, never on every letter. Full tashkeel pushes the voice towards formal Arabic. Mark:
   - brand and foreign words: وَن هاوْس، بورْدْيوم، سوفْت كْلوز، سْمارْت هوم
   - المحارة: always write it محَارَه / المحَارَه (the owner corrected this; the plain spelling is mispronounced)
   - words the model has misread before: نِتّ
   - a shadda or vowel wherever a word could be read two ways.
3. Run `python3 social/voice.py check <file>`. It is free, and it shows the cost, the credits left, and lines that still need diacritics.
4. Run `say`. Lines already generated come from the cache and cost nothing.
5. Run `verify`. Whisper listens back to every line.
6. For any flagged line, fix only its text and run `redo <file> <line>`. Never regenerate the whole script to fix one word.
