---
name: client-site-starter
description: Turn a business name and what they do into a full premium animated website build prompt for Lovable or Claude Code.
---

# Client Site Starter

Input: a business name, what they do, and the city. Anything else (colors, logo, phone, reviews, photos) is a bonus.

Output: one copy-paste build prompt for Lovable or Claude Code, plus a short note of what was guessed.

## Step 1: Gather facts (keep it light)
- Web search the business once or twice: services, phone, address, hours, Google rating and review count, any existing site or social pages.
- Never invent a phone number, address, review count or quote. Use placeholders like [PHONE] when not found.
- Note brand colors from their logo or social pages if visible; otherwise pick a palette that fits the industry and say so.

## Step 2: Plan the site
Pick ONE signature scroll moment that fits the trade (a paint roller wiping color across the hero for a painter, a wrench turning for a plumber, a food truck rolling in for a food truck).

Sections, in order (drop any that don't fit):
1. Hero: what they do + city, big call/book button, phone visible
2. Services (cards with small hover motion)
3. Why us / trust: reviews, years, licensed and insured badges
4. Work gallery or before/after slider
5. Service area (city list or map)
6. FAQ
7. Contact / quote form + sticky mobile call button

## Step 3: Write the prompt
Include:
- Stack: React + Vite (or the stack the user names), Tailwind, GSAP with ScrollTrigger (pin and scrub only where it adds value), optional Lenis smooth scroll, Three.js only if the signature moment needs it.
- Performance rules: respect prefers-reduced-motion, lazy-load heavy assets, lighter hero effect on mobile, target Lighthouse mobile 85+.
- SEO basics: page title, meta description, LocalBusiness JSON-LD with the real name, address and phone or placeholders. Generate the JSON-LD with `python3 scripts/localbusiness_jsonld.py --name ... --type Plumber --city ... --state ...` (run `--list-types` for types) and paste its output into the prompt. Only pass a rating and review count you actually found.
- Design tokens: colors, fonts (one display, one body), spacing.
- Section-by-section spec with the exact animation for each.
- A footer credit line with the user's studio name, or [STUDIO NAME].

## Step 4: Hand it over
Post the prompt in a code block, then 2-4 bullets of what was guessed or left as placeholders. Offer to run the site-critic skill on the plan before building.
