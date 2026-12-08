import { defineConfig } from 'astro/config';

export default defineConfig({
  /* Served from the project path https://baranga69.github.io/portfolio-website/,
     so `base` MUST match the repo name — without it every asset resolves against
     the domain root and 404s, and the page silently drops to Georgia and Arial.
     Remove `base` (and point `site` at the domain) only if a custom domain is
     put in front, since that serves from a root instead. */
  site: 'https://baranga69.github.io',
  base: '/portfolio-website',
  compressHTML: true,
  build: {
    inlineStylesheets: 'always',
  },

});
