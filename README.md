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

## Custom domain + Cloudflare (proxied, cached)

DNS is hosted at Cloudflare. Target: `stevenconnell.net` proxied through Cloudflare's edge in front of GitHub Pages.

**Recommended order (avoids the TLS redirect loop):**

1. In Cloudflare DNS, add the apex records pointing at GitHub Pages, initially **DNS only** (grey cloud):

   | Type  | Name | Value               |
   | ----- | ---- | ------------------- |
   | A     | @    | 185.199.108.153     |
   | A     | @    | 185.199.109.153     |
   | A     | @    | 185.199.110.153     |
   | A     | @    | 185.199.111.153     |
   | AAAA  | @    | 2606:50c0:8000::153 |
   | AAAA  | @    | 2606:50c0:8001::153 |
   | AAAA  | @    | 2606:50c0:8002::153 |
   | AAAA  | @    | 2606:50c0:8003::153 |
   | CNAME | www  | stevenconnell.net   |

2. Wait until **GitHub → Settings → Pages** shows the certificate issued for `stevenconnell.net`, then enable **Enforce HTTPS** there.
3. Switch the apex records to **Proxied** (orange cloud) in Cloudflare.
4. In Cloudflare **SSL/TLS**, set the encryption mode to **Full** and enable **Always Use HTTPS**.
5. Add a cache rule for fingerprinted assets (`/css/*` and `/js/*`): cache eligible, long edge TTL — safe because Hugo fingerprints filenames.

> **Why this order:** enabling the Cloudflare proxy + Full (strict) before GitHub has issued its certificate causes an HTTPS redirect loop. Let GitHub issue the cert over DNS-only first, then turn on the proxy.

## Roadmap

- Add Steven's bio details and portrait to `content/about/index.md`.
- Add Steven's real email and socials to `content/contact.md`, set `draft: false`, and restore the Contact entry in the `hugo.yaml` menu.
- Add remaining projects with `hugo new work/<slug>/index.md` (see `archetypes/work.md`).
- At launch: set `params.noindex: false` in `hugo.yaml` to go public.
