# StevenConnell.net

Portfolio site for Steven Connell — fashion designer, senior at Savannah College of Art & Design (SCAD).

Built with [Hugo](https://gohugo.io) and [Tailwind CSS v4](https://tailwindcss.com). The design system theme is applied, driven by `assets/css/tokens/` + `layouts/`.

## Prerequisites

- [Hugo](https://gohugo.io/installation/) v0.173.1+ (the version CI uses is in `.github/workflows/deploy.yml`)
- Node.js 22+

## Local development

```bash
npm install       # first time only
npm run dev       # hugo server with drafts at http://localhost:1313
```

Other scripts:

```bash
npm run build      # production build to ./public
```

## Project layout

- `content/` — Markdown pages (Home, Work + collections, About, Contact).
- `layouts/` — Hugo templates (flattened v0.146+ system: `baseof.html`, `_partials/` (head, css, header, footer, img, project-card), `home.html`, `work/list.html`, `work/single.html`, `about.html`, `contact.html`, `page.html`).
- `assets/css/main.css` — Tailwind entry + design tokens (single place to restyle).
- `static/CNAME` — custom domain marker for GitHub Pages.
- `.github/workflows/deploy.yml` — CI build + deploy.

## Contact form

`layouts/_partials/contact-form.html` and `assets/js/contact-form.js` post to `/api/contact`. Cloudflare sends that path to the `cf-emailsender` Worker in the [andrewconnell.com repo](https://github.com/andrewconnell/andrewconnell.com), which checks the message and emails it. The recipient's address is a setting there. Do not add it to this repo, which is public.

The local server has no `/api/contact`, so a message sent from `localhost` fails.

## Image copyright

The build writes the notice from `params.imageCopyright` in `hugo.yaml` into every image it resizes. Full-size originals are not published.

List an image Steven does not own in the page's front matter, by file name or glob. A pattern that matches no image fails the build.

```yaml
imagesNotMine:
  - "photo.jpg"
```

The deploy workflow runs `scripts/verify-image-copyright.py`, which fails if a published image has no notice. When you list an image in `imagesNotMine`, also pass the start of its file name to that script in `.github/workflows/deploy.yml`.

## Search engines and AI agents

| What | Where it comes from |
| --- | --- |
| Canonical URL, Open Graph and Twitter tags | `layouts/_partials/social-meta.html` |
| JSON-LD structured data | `layouts/_partials/json-ld.html`, with facts from `params.person` in `hugo.yaml` |
| Markdown version of each page (`index.md`) | `layouts/all.markdown.md` |
| `llms.txt` and `llms-full.txt` | `layouts/home.llmstxt.txt`, `layouts/home.llmsfulltxt.txt` |
| `/.well-known/ai-catalog.json` | `layouts/home.aicatalog.json` |
| `robots.txt` AI policy: search and live answers allowed, model training not | `data/aiCrawlers.yaml` |

While `params.noindex` is `true`, `robots.txt` blocks every crawler and the AI policy is not written.

## Deployment (GitHub Pages)

Pushes to `main` trigger `.github/workflows/deploy.yml`, which builds with Hugo and publishes to GitHub Pages.

One-time repo setup:

1. **Settings → Pages → Build and deployment → Source:** select **GitHub Actions**.
2. **Settings → Pages → Custom domain:** enter `stevenconnell.net` and save. (The `static/CNAME` file keeps this set across deploys.)

## Domains and Cloudflare

| What | Where it is set |
| --- | --- |
| DNS records for all four domains | `zones/*.yaml`. [Zonekeeper](https://github.com/andrewconnell/zonekeeper) comments a plan on each pull request and applies it on merge. |
| Redirect rules and header rules | `scripts/cloudflare-rules.py`, run by hand |
| SSL/TLS mode (**Full**) and DNSSEC | Cloudflare dashboard |

The SSL/TLS mode is **Full**, not **Full (strict)**: GitHub may not be able to renew its certificate behind the Cloudflare proxy, and strict mode would take the site down when the old one expires.

### Rules

`scripts/cloudflare-rules.py` creates or updates these rules, and leaves every other rule alone:

- `bystevenconnell.com`, `.net` and `.design`, with and without `www`: every address redirects (301) to the `stevenconnell.net` home page.
- A request that accepts `text/markdown` and not `text/html` gets the page's `index.md`.
- Pages send `Vary: Accept`, and the home page sends `Link` headers for `llms.txt` and `llms-full.txt`.

To run it, create a Cloudflare API token with **Zone > Zone > Read**, **Zone > Single Redirect > Edit** and **Zone > Transform Rules > Edit** on the four zones.

```bash
read -rs CLOUDFLARE_API_TOKEN && export CLOUDFLARE_API_TOKEN
scripts/cloudflare-rules.py           # show what would change
scripts/cloudflare-rules.py --apply   # change it
```

## Roadmap

- Add Steven's bio details to `content/about/index.md`, and social links as `params.socials` in `hugo.yaml`.
- Add remaining projects with `hugo new work/<slug>/index.md` (see `archetypes/work.md`).
- At launch: set `params.noindex: false` in `hugo.yaml` to go public.
