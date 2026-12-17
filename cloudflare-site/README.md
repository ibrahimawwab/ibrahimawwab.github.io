# Ibrahim Awwab — Cloudflare Pages site

A separate static-site build prepared for Cloudflare Pages. It lives in the `cloudflare-site/` folder on the `cloudflare-pages` branch so it does not replace or disrupt the existing GitHub Pages website.

## Cloudflare Pages deployment settings

- Project name suggestion: `ibrahim-awwab-official` (subject to availability)
- Production branch: `cloudflare-pages`
- Root directory: leave blank
- Build command: `exit 0`
- Build output directory: `cloudflare-site`
- Framework preset: `None`

Cloudflare will assign the actual `*.pages.dev` address after the Pages project is created. The current canonical URL, Open Graph URL, structured-data IDs, robots.txt and sitemap use the proposed hostname `https://ibrahim-awwab-official.pages.dev/`; verify that the assigned hostname matches before production launch. If Cloudflare assigns another name, update those references consistently first.

## Included

- Responsive professional profile and full biography summary adapted from the linked EverybodyWiki page.
- Verified public profile links collected from the existing GitHub website repository and profile README.
- Person, WebSite and ProfilePage JSON-LD.
- Canonical URL, social sharing metadata, robots.txt, XML sitemap, favicon and security headers.

## Accuracy note

EverybodyWiki is community-edited. The education entries on that page are explicitly attributed to it and are not represented as independently verified by this website. The site does not invent publications, awards, appointments or affiliations. The existing GitHub Pages site remains unchanged by this separate folder.
