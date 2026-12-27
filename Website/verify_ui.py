"""Local website checks. Uses real files, no fake installer downloads."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os
root=Path(__file__).parent.resolve()
out=Path(os.environ.get('NEKO_TEST_OUTPUT',root/'captures')).resolve();out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    for width in (360,390,768,1440):
        page=browser.new_page(viewport=dict(width=width,height=1000),locale='it-IT',reduced_motion='reduce',color_scheme='light')
        errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
        page.goto((root/'index.html').as_uri())
        page.wait_for_function("document.querySelector('#grid').childElementCount===25")
        page.evaluate("Array.from(document.images).forEach(i=>i.loading='eager')")
        page.wait_for_function("Array.from(document.images).filter(i=>!i.loading||i.loading!=='lazy').every(i=>i.complete&&i.naturalWidth)")
        assert page.evaluate('document.documentElement.scrollWidth')<=width
        assert page.locator('#active').inner_text()=='Neko'
        assert page.locator('.byline').count()==1
        assert page.locator('.social-cards a').count()==2
        for anchor in page.locator('a[href^="#"]').evaluate_all('(aa)=>aa.map(a=>a.hash)'):
            assert page.locator(anchor).count(), anchor
        page.locator('#search').fill('not-a-companion')
        assert page.locator('#store-count').inner_text().startswith('0 / 25')
        assert page.locator('#grid button').count()==0
        page.locator('#search').fill('')
        page.select_option('#category','Animali')
        assert 0<page.locator('#grid button').count()<25
        page.select_option('#category','')
        # Package served from the local offline bundle must match the distributable byte for byte.
        page.locator('#grid button').first.click()
        assert page.locator('dialog[open]').is_visible()
        page.wait_for_selector('dialog a[href]')
        with page.expect_download() as downloaded: page.locator('dialog a').click()
        assert downloaded.value.path().read_bytes()==(root/'media/Neko.nekopack').read_bytes()
        page.keyboard.press('Escape')
        assert page.locator('dialog[open]').count()==0
        page.locator('#theme').click()
        page.wait_for_function("document.documentElement.classList.contains('dark')")
        page.evaluate('window.scrollTo(0,0)')
        page.screenshot(path=str(out/f'website-{width}-dark.png'))
        page.locator('#lang').click()
        assert page.locator('html').get_attribute('lang')=='en'
        assert page.locator('#active').inner_text()=='Neko'
        assert page.evaluate('document.documentElement.scrollWidth')<=width
        page.locator('#auto-theme').click()
        page.wait_for_function("!document.documentElement.classList.contains('dark')")
        page.emulate_media(color_scheme='dark')
        page.wait_for_function("document.documentElement.classList.contains('dark')")
        page.emulate_media(color_scheme='light')
        page.locator('#lang').click()
        if width<=768:
            page.locator('#menu').click();assert page.locator('#menu').get_attribute('aria-expanded')=='true'
            page.keyboard.press('Escape');assert page.locator('#menu').get_attribute('aria-expanded')=='false'
        page.evaluate('window.scrollTo(0,0)')
        page.screenshot(path=str(out/f'website-{width}-light.png'),full_page=width==1440)
        assert not errors,errors
        print(width,'PASS: responsive, anchors, filters, real pack download, languages, system/manual themes, dialog, menu')
        page.close()
    browser.close()
