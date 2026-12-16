# web-agency-skills

Claude skills for freelance web developers and small studios that build animated sites for local businesses.

| Skill | What it does |
|---|---|
| `site-critic` | Honest second opinion on a site idea, design choice or finished build, benchmarked against top sites in the same industry, with a small usage-capped team of subagents. |
| `client-site-starter` | Turns a business name and trade into a full animated (GSAP / Three.js) build prompt for Lovable or Claude Code. |
| `prospect-check-and-pitch` | Checks whether a local business already has a real website and drafts a short pitch for you to send. |
| `site-launch-and-handoff` | Pre-launch check (mobile, speed, links, SEO), invoice details and a plain-language client handoff guide. |

## Install

**Claude Code:** copy any folder from `skills/` into `~/.claude/skills/` (personal) or `.claude/skills/` in your project.

```bash
git clone https://github.com/allek12333/web-agency-skills.git
cp -r web-agency-skills/skills/* ~/.claude/skills/
```

**Claude.ai / Claude app:** zip a single skill folder (e.g. `site-critic/`) and upload it under Settings > Capabilities > Skills.

## License

MIT
