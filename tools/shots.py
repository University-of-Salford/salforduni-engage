import sys, asyncio
from playwright.async_api import async_playwright
pages = sys.argv[1:]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for spec in pages:
            path, w, name = spec.split('|')
            pg = await b.new_page(viewport={'width': int(w), 'height': 900})
            await pg.goto('http://localhost:8765/scicomm/' + path, wait_until='load')
            await pg.wait_for_timeout(1800)
            await pg.screenshot(path=f'/home/claude/shots/{name}.png', full_page=True)
            await pg.close()
        await b.close()
asyncio.run(main())
