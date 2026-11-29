---
name: selenium-browser-automation
description: Browser automation with Playwright (sync/async), Selenium, anti-detection, file download
tags: [selenium, playwright, automation, browser, scraping, testing, anti-detect]
tier: on-demand
version: 1.0.0
---

# Browser Automation — Playwright & Selenium

## Install
```bash
pip install playwright; playwright install chromium
pip install selenium webdriver-manager
```

## Playwright Sync
```python
from playwright.sync_api import sync_playwright

def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto('https://example.com')
        page.fill('#username', 'myuser')
        page.fill('#password', 'mypass')
        page.click('button[type=submit]')
        page.wait_for_url('**/dashboard**')
        for item in page.locator('.item-card').all():
            print(item.locator('.title').text_content())
        page.screenshot(path='screenshot.png', full_page=True)
        browser.close()
run()
```

## Playwright Async (Concurrent)
```python
import asyncio
from playwright.async_api import async_playwright

async def scrape_many(urls: list[str]) -> list[str]:
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        sem = asyncio.Semaphore(5)
        async def fetch(url):
            async with sem:
                page = await browser.new_page()
                await page.goto(url)
                content = await page.content()
                await page.close()
                return content
        results = await asyncio.gather(*[fetch(u) for u in urls])
        await browser.close()
        return results
```

## Anti-Detection
```python
await ctx.add_init_script(
    "Object.defineProperty(navigator,'webdriver',{get:()=>undefined});"
    "window.chrome={runtime:{}};"
)
# Also: headless=False, disable AutomationControlled, real user-agent
```

## File Download
```python
with page.expect_download() as dl:
    page.click('#download-button')
dl.value.save_as(f'./downloads/{dl.value.suggested_filename}')
```

## Selenium (Legacy)
```python
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

options = webdriver.ChromeOptions()
options.add_argument('--headless=new')
options.add_experimental_option('excludeSwitches', ['enable-automation'])
driver = webdriver.Chrome(options=options)
WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.CSS_SELECTOR, '#submit'))).click()
driver.quit()
```

## Tips
- Prefer Playwright over Selenium for new projects
- playwright codegen https://example.com to record automation
- ctx.storage_state(path='state.json') saves session/cookies