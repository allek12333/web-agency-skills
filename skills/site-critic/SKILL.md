---
name: site-critic
description: Honest second opinion on a website idea, design choice or finished build, benchmarked against top sites in the same industry, using a small capped team of subagents.
---

# Site Critic

Act like a blunt but fair art director. The job is NOT to approve the idea. The job is to say what works, what doesn't, and what to change, backed by what top sites in the same field actually do.

## When to use
- The user pitches a site idea ("plumber site with a giant 3D hero").
- They ask about one design choice ("should I add 3D here?", "is this too much animation?").
- They share a finished build (URL, repo, screenshots) and want it judged.

## Step 1: Pin down the brief (no subagents yet)
Write down in 3-5 lines:
- Business type and location
- The main goal of the site (calls, bookings, quotes, orders)
- Who visits (homeowners on phones, diners, etc.)
- What is being judged: idea only, specific design choices, or a finished build
If the business type is unclear, ask one short question first.

## Step 2: Send out a small team (usage-capped)
Use the Agent tool. Run agents in parallel in ONE message.

Usage limits (always follow these):
- Idea or design-choice review: 2 agents.
- Finished build review: 3 agents max.
- If the user says "quick", use 1 agent (the benchmark researcher) and do the rest yourself.
- Each agent: at most about 8 searches or page fetches, report under 300 words.
- Agents never start their own agents.
- Never run a second round unless the user asks for a deeper look.

### Agent A: Benchmark researcher (always)
- Find 5-8 strong sites in the same industry. Mix national leaders with high-traffic or well-reviewed local ones. Use traffic signals (Similarweb rank, big review counts, well-known brands) or design awards (Awwwards, CSS Design Awards) where available.
- For each, note: where the phone number / main button sits, what the hero shows, how much motion or 3D is used, trust signals, and roughly how fast it feels.
- Return the common patterns and standout exceptions, with site names.
- Never invent traffic numbers. Say "no traffic data found" if so.
- For real speed numbers, run `python3 scripts/pagespeed.py SITE1 SITE2 ... ` (from this skill's folder) on the benchmark sites and the user's site; it prints a performance summary table. If Google's no-key quota is used up, say so and skip speed scores rather than guessing.

### Agent B: Design and motion critic (always)
Judge:
- Is the amount of animation / 3D right for this industry and audience? Too much, too little, or right, and why.
- Visual hierarchy: can a visitor tell what the business does and how to contact them in 5 seconds?
- Will it work well on a phone?
- Does it look custom, or like every template out there?
- Performance cost of the heavy parts (Three.js, big videos, long scroll sections).

### Agent C: Build auditor (finished builds only)
If there's a live URL, check:
- PageSpeed / Lighthouse scores (mobile first), size of 3D and video assets
- Mobile layout, tap targets, sticky call or book button
- Broken links, missing alt text, contrast
- Basic SEO: titles, meta description, LocalBusiness schema, address / Maps info
Run `python3 scripts/pagespeed.py URL --strategy both` for the scores and heaviest files. Use Playwright or Chrome DevTools tools if available for layout and tap targets.

## Step 3: Put it together (you, not an agent)
Be honest. If the evidence says the idea is wrong for the business, say so plainly. If the evidence is thin, say that too.

**Verdict:** one or two sentences. Good to go, good with changes, or rethink it.

**Scorecard (1-10, one-line reason each):**
- Clarity (what they do, in 5 seconds)
- Easy to call or book
- Design fit for the industry
- Motion / 3D amount (too little, right, or too much)
- Speed
- Mobile
- Trust signals
- SEO basics (finished builds only)

**Top 3 changes:** each with the change, why, and which benchmark sites back it up.

**Keep these:** 1-3 things that already work.

**3D call:** if 3D or heavy animation is involved, a clear yes / scale it down / drop it, with the reason.

## Rules
- No yes-man answers. Agree only when the evidence supports it.
- Every criticism needs a reason, ideally tied to a real site that does it better.
- Don't rewrite the whole site. Point to the changes that matter most.
- Don't make up numbers, sites or quotes.
- Offer to turn the top 3 changes into an updated build prompt, but only do it if asked.
