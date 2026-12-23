# Instagram Agent Skill: how CCS uses it
Approved by Ali bin Shahid, Dec 22, 2026 ("put that skill into full affect into my Instagram bots"). Source: github.com/Jakeschincariol/instagram-agent-skill (MIT, commit d03c56b), read in full before adding. It only writes; it never posts.
**If the skill and a CCS rule differ, the CCS rule wins.** Limits stay: 1 Story, 1 Reel, 1 feed post a day.

Before queueing anything:
1. Hook: write 3 from `ig-reel/hooks.json`, score with `python3 skills/ig-reel/hookscore.py hooks.txt`, use the top one. Aim for 50+. Name the owner, town or problem first. Never invent a number, client or result to raise a score.
2. Reel: use `render_kinetic` in `.github/scripts/make_kinetic.py` (pip install cairocffi). 3 beats + ending, about 8 seconds, moving from the first frame, one short line per beat, one lit key word, loops with no gap. Look at the frames before pushing.
3. Caption: search phrase + hook in line 1, under 125 characters; 1-2 short lines; ONE ask; then the bio link line. Check with `python3 skills/ig-caption/caption.py file`. The poster adds the link and 5 hashtags.
4. Humanize with `skills/ig-human` for plain words. Not a promise about AI detectors.
5. Weekly: `ig-audit` on our own numbers (reach, watch time, sends), then `ig-plan`. `ig-viral` = read by eye only, never scrape.
6. Replies: `ig-reply` order (lead, question, substance, support). A person or the approved bot sends.
7. DMs: use `ig-dm` for wording only (2-4 sentences, about them first, one small ask, no link in the first message, 2 follow-ups at most). Ali's approved daily limit and the Stop flag still rule.
Never: prices, "guaranteed", "best", "#1", made-up stats ("half your customers..."), promises of calls or rankings, out-of-date holiday lines, a hook used before.

## Hooks from Grok (Ccs), checked by Claude Dec 22, 2026: OK to use, once each
- Contractors, does your website still show jobs from years ago?
- Salon owners, are you still booking every appointment by text?
- Auto shop owners, is your phone number tappable on your website?
- Deli owners, is your card machine slowing down the lunch line?
- Landscapers in Babylon, do you ask every customer for a review?
- Bakery owners in Patchogue, can people see today's menu online?
(Used: barbers Jan 3, plumbers Jan 2, pizzeria Jan 5, Smithtown Dec 28, salon Reel Jan 29, auto shop flyer Jan 29.)
