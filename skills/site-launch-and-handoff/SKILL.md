---
name: site-launch-and-handoff
description: Run a pre-launch check on a finished client site, then prepare the invoice details and a simple handoff guide for the client.
---

# Site Launch and Handoff

Input: the live or preview URL, the client's business name, and the agreed price (if given).

## Part 1: Launch check
Use Playwright or PageSpeed Insights if available. Report pass / fix for each:
- **Mobile:** layout at 375px and 768px, tap targets, sticky call button works, no sideways scroll
- **Speed:** PageSpeed mobile score, largest files (3D models, videos, images), suggest compression if heavy
- **Animations:** smooth on mobile, prefers-reduced-motion respected, nothing blocks content from showing
- **Links and forms:** no broken links, phone link opens the dialer, contact form actually submits
- **SEO basics:** page title, meta description, LocalBusiness schema, correct name/address/phone everywhere, favicon, social share image
- **Trust:** real reviews and photos, no leftover placeholders like [PHONE] or lorem ipsum
- **Domain:** HTTPS works, www and non-www both reach the site

End with "Must fix before launch" and "Nice to have".

## Part 2: Invoice details
Draft a simple invoice to copy into whatever tool the user uses: studio name, client name, date, line items, total, and payment instructions as the user gives them. Never invent a price. Use [PRICE] if not given.

## Part 3: Client handoff guide
One-page plain-language guide for the client:
- Their site link and what's on it
- How to request changes and how to reach the developer
- What's included (hosting, domain, edits) and what costs extra, using only what the user states, otherwise placeholders
- A tip on getting more Google reviews

Offer it as a doc or PDF. Never send anything to the client. The user reviews and sends it.
