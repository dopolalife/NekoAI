"""Read-only network checks for GitHub release discovery with a local copy of the website."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import tempfile,mimetypes
with sync_playwright() as pw,tempfile.TemporaryDirectory() as tmp:
 browser=pw.chromium.launch()
 root=Path(__file__).parent.resolve()
 for width in (1440,390):
  p=browser.new_page(viewport=dict(width=width,height=1000),locale='it-IT',reduced_motion='reduce')
  p.set_default_timeout(12000)
  errors=[]
  p.on("pageerror",lambda e: errors.append(str(e)))
  def serve(route):
   file=root/route.request.url.split('/')[-1]
   if '/media/' in route.request.url:file=root/'media'/file.name
   if file.is_file():route.fulfill(path=file,content_type=mimetypes.guess_type(file)[0] or 'application/octet-stream')
   else:route.abort()
  p.route('https://localhost/**',serve)
  p.goto('https://localhost/index.html')
  p.wait_for_function("status!=='loading'")
  print('live',width,p.inner_text('#quick'))
  assert p.evaluate("status")=='live',p.inner_text('#quick')
  assert p.locator('.platforms article').count()==3
  assert p.evaluate('document.documentElement.scrollWidth')<=width
  p.screenshot(path=f'{tmp}/{width}.png')
  p.route('https://api.github.com/**',lambda route:route.abort())
  p.reload()
  p.wait_for_function("status==='error'||status==='snapshot'")
  assert p.locator('a[href="https://github.com/dopolalife/NekoAI/releases"]').count()>=1
  assert not errors,errors
  p.goto((root/'index.html').as_uri())
  assert p.evaluate("status==='local'")
  for href in p.locator('.installers a').evaluate_all("aa=>aa.map(a=>a.getAttribute('href'))"):
   from urllib.parse import unquote
   assert (root/unquote(href)).is_file()
  print('offline',width,p.inner_text('#quick'))
  p.close()
 browser.close()
