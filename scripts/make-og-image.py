"""Screenshot /og/ (src/pages/og.astro) into public/og.png, the link-preview card.
Needs `npm run build && npx astro preview` running on port 4321, and Playwright.
Run: python3 scripts/make-og-image.py"""
import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width': 1200, 'height': 630})
        await pg.emulate_media(color_scheme='light', reduced_motion='reduce')
        await pg.goto('http://localhost:4321/portfolio-website/og/')
        await pg.wait_for_timeout(800)
        await pg.screenshot(path='public/og.png')
        await b.close()

asyncio.run(main())
