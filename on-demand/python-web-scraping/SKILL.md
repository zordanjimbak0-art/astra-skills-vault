---
name: python-web-scraping
description: Python web scraping with httpx async, Playwright, BeautifulSoup, selectolax, anti-bot
tags: [python, scraping, playwright, httpx, beautifulsoup, async, anti-bot]
tier: on-demand
version: 1.0.0
---

# Python Web Scraping — Production Guide

## Install
```bash
pip install httpx[http2] playwright beautifulsoup4 lxml selectolax tenacity
playwright install chromium
```

## Async httpx (High-Volume, Static Sites)
```python
import asyncio, httpx
from tenacity import retry, stop_after_attempt, wait_exponential

HEADERS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}

@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
async def fetch(client: httpx.AsyncClient, url: str) -> str:
    resp = await client.get(url, headers=HEADERS, follow_redirects=True)
    resp.raise_for_status()
    return resp.text

async def scrape_many(urls: list[str], concurrency: int = 20) -> list[str]:
    sem = asyncio.Semaphore(concurrency)
    async with httpx.AsyncClient(http2=True, timeout=30) as client:
        async def bounded(url):
            async with sem:
                return await fetch(client, url)
        return await asyncio.gather(*[bounded(u) for u in urls])
```

## Playwright (JS-Heavy Sites)
```python
from playwright.async_api import async_playwright

async def scrape_js(url: str) -> str:
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        ctx = await browser.new_context(user_agent='Mozilla/5.0 ...')
        page = await ctx.new_page()
        await page.route('**/*.{png,jpg,woff2}', lambda r: r.abort())
        await page.goto(url, wait_until='networkidle', timeout=30_000)
        await page.wait_for_selector('.results-list', timeout=10_000)
        content = await page.content()
        await browser.close()
        return content
```

## Anti-Detection
```python
await ctx.add_init_script(
    "Object.defineProperty(navigator, 'webdriver', {get: () => undefined});"
)
# Also set: locale, timezone_id, viewport, real user-agent
```

## Parsing (selectolax — 10x faster)
```python
from selectolax.parser import HTMLParser

def parse_products(html: str) -> list[dict]:
    tree = HTMLParser(html)
    return [{
        'title': n.css_first('.title').text(strip=True),
        'price': n.css_first('.price').text(strip=True),
    } for n in tree.css('.product-card')]
```

## Tips
- Rotate User-Agent per request
- Random delay: await asyncio.sleep(random.uniform(0.5, 2.0))
- Save progress to JSON for resumeable scrapes
- Respect robots.txt and rate limits