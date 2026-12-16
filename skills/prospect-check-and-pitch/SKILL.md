---
name: prospect-check-and-pitch
description: Check whether a local business already has a real website, rate the opportunity, and draft a short pitch message for the user to send themselves.
---

# Prospect Check and Pitch

Input: a business name and city (and optionally a link to a spec site built for them).

## Part 1: Do they already have a real site?
Search several ways before deciding (name + city, name + trade, phone number if known). Check:
- An actual website on their own domain? Open it.
- Or only directory pages (Yelp, Angi, BBB, auto-generated listing pages, Google Business profile), Facebook or Instagram?
- If they have a site: is it a cheap template, outdated, broken on mobile, or slow?

If they have a site, run `python3 scripts/site_sniff.py DOMAIN` (Python 3, standard library only). It reports whether the site loads, HTTPS, mobile viewport, the builder it was made with (Wix, GoDaddy, Thryv, Topline Pro and others), copyright year, tap-to-call link and a rough verdict. Treat its verdict as a hint: still open the site and look. If the script can't run, check the same things by hand.

Verdict, one of:
- **No site:** strong prospect
- **Weak site:** template, outdated or broken; good prospect for a redesign pitch
- **Solid site:** skip, or only pitch if there is a clear gap

Also note: Google rating and review count (strong reviews + no site = best target), years in business, and how they seem to get customers.
Never guess. If the search is unclear, say what you found and where you looked.

## Part 2: Draft the pitch (only if not "Solid site")
Write it in the user's voice, first person, short and friendly. No fake urgency.
- 4-6 sentences for a DM or text, up to 8 for email.
- Open with something specific to them (their reviews, their work, their area).
- Say what was made or can be made, and the one thing it would do for them (more calls, a site as good as their reviews).
- Include the spec site link if there is one.
- End with a soft ask, like a quick call.
- Offer a Spanish version if the business looks Spanish-speaking.

Output the verdict and the draft. NEVER send the message. The user reviews and sends it.
