"""Run after build.py with playwright and chromium installed."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import tempfile
with sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
 browser=pw.chromium.launch()
 for width in (1440,390):
  p=browser.new_page(viewport=dict(width=width,height=890),locale='it-IT',reduced_motion='reduce')
  errors=[]
  p.on("pageerror",lambda e: errors.append(str(e)))
  p.goto(Path(__file__).with_name('index.html').resolve().as_uri())
  p.set_default_timeout(4000)
  p.screenshot(path=f'{tmp}/{width}.png')
  if Path('../../../work/site').exists():p.screenshot(path=f'../../../work/site/{width}.png')
  assert p.evaluate("document.documentElement.scrollWidth")<=width
  assert p.locator('#grid button').count()==25
  assert p.inner_text('#active')=='Neko' and 'Barboni Dennis' in p.inner_text('.byline')
  p.click('#next')
  assert p.inner_text('#active')=='Kitsune'
  p.click('#lang')
  p.click('#theme')
  p.fill('#search','Yuki')
  assert p.locator('#grid button').count()==1
  p.click('#grid button');p.select_option('#motion','40');p.click('#star')
  with p.expect_download() as dl:p.click('dialog a')
  assert dl.value.path().read_bytes()==Path('media/Yuki.nekopack').read_bytes()
  p.keyboard.press('Escape');p.fill('#search','');p.click('#favs')
  assert p.locator('#grid button').count()==1
  assert not errors,errors
  print(width,'ok')
 browser.close()
