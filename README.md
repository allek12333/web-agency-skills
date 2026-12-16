# web-agency-skills

Claude skills for freelance web developers and small studios that build animated sites for local businesses.

| Skill | What it does |
|---|---|
| `site-critic` | Honest second opinion on a site idea, design choice or finished build, benchmarked against top sites in the same industry, with a small usage-capped team of subagents. |
| `client-site-starter` | Turns a business name and trade into a full animated (GSAP / Three.js) build prompt for Lovable or Claude Code. |
| `prospect-check-and-pitch` | Checks whether a local business already has a real website and drafts a short pitch for you to send. |
| `site-launch-and-handoff` | Pre-launch check (mobile, speed, links, SEO), invoice details and a plain-language client handoff guide. |

## Helper scripts

Some skills include small Python scripts in a `scripts/` folder. They need only Python 3 (standard library, nothing to `pip install`) and an internet connection. Claude runs them for you when the skill calls for it, and you can run them yourself too:

| Script | Skill | What it does |
|---|---|---|
| `pagespeed.py` | site-launch-and-handoff, site-critic | Google PageSpeed (Lighthouse) scores, speed numbers and heaviest files for one or more sites |
| `check_links.py` | site-launch-and-handoff | Crawls the site and lists broken links and images, plus phone and email links |
| `seo_check.py` | site-launch-and-handoff | HTTPS and www redirects, title, meta description, viewport, favicon, share image, LocalBusiness schema |
| `find_placeholders.py` | site-launch-and-handoff | Finds leftover `[PHONE]`, lorem ipsum, 555 numbers and example.com emails |
| `site_sniff.py` | prospect-check-and-pitch | Checks a prospect's site: loads, HTTPS, mobile-ready, which builder made it, copyright year |
| `localbusiness_jsonld.py` | client-site-starter | Generates LocalBusiness JSON-LD with clear placeholders for anything unknown |

Every script has `--help`. `pagespeed.py` works without a key until Google's shared quota runs out; set `PSI_API_KEY` to a free key from Google to avoid that.

## Install

**Claude Code:** copy any folder from `skills/` into `~/.claude/skills/` (personal) or `.claude/skills/` in your project.

```bash
git clone https://github.com/allek12333/web-agency-skills.git
cp -r web-agency-skills/skills/* ~/.claude/skills/
```

**Claude.ai / Claude app:** zip a single skill folder (e.g. `site-critic/`) and upload it under Settings > Capabilities > Skills.

## License

MIT
