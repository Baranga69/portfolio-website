# Setup

```bash
npm install
npm run dev      # http://localhost:4321
npm run build    # outputs to ./dist
```

## Deploying to GitHub Pages

Deploys from `.github/workflows/deploy.yml` on every push to `main`.

The site is served from the custom domain <https://baranga.works>. Because that
is a domain root, `astro.config.mjs` sets **no** `base` — assets resolve against
`/`. Only set `base` if the site moves back to a github.io project path such as
`https://baranga69.github.io/portfolio-website/`, and remove it again if a
custom domain is ever put back in front. Getting this wrong 404s every asset and
the page silently falls back to Georgia and Arial.

The custom domain is stored in the repo's Pages settings, not in a `CNAME` file.
That is correct for Actions-based deploys.

One manual step, once: **Settings → Pages → Source → "GitHub Actions."** Until
that is set the workflow runs but the deploy step fails, because no Pages site
exists to publish to.

## Fonts

One variable face, Archivo, with both the `wght` and `wdth` axes. The design
uses width (expanded / normal / condensed) as its hierarchy, so the width axis
is not optional. It is self-hosted: the latin slice of the `wdth` build comes
from `@fontsource-variable/archivo@5.3.1`, which `npm run font` installs
without touching the lockfile (it runs automatically before `dev` and `build`),
and is bundled by Vite at build time. No third-party requests at runtime.
