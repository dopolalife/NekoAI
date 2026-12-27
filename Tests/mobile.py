"""Mobile browser integration tests; native Android/iOS and live providers are not covered."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import threading,http.server,os
root=Path(__file__).resolve().parents[1]
out=Path(os.environ.get('NEKO_TEST_OUTPUT',root/'Tests/captures')).resolve();out.mkdir(parents=True,exist_ok=True)
os.chdir(root/'Source/Mobile/dist')
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
http=http.server.ThreadingHTTPServer(('127.0.0.1',0),Quiet)
threading.Thread(target=http.serve_forever,daemon=True).start()
with sync_playwright() as pw:
 browser=pw.chromium.launch()
 context=browser.new_context(viewport=dict(width=390,height=844),is_mobile=True,has_touch=True,reduced_motion='reduce')
 p=context.new_page();errors=[];p.on('pageerror',lambda e: errors.append(str(e)))
 p.clock.install()
 p.goto('http://127.0.0.1:%s/'%http.server_port)
 p.wait_for_selector('.pet-grid button')
 assert p.locator('.pet-grid button').count()==25
 assert p.locator('.pet-grid button[aria-pressed=true]').inner_text()=='Neko'
 p.locator('.pet-grid button').nth(1).click()
 assert p.locator('.pet-name').inner_text()=='Kitsune'
 assert p.locator('.pet-grid button[aria-pressed=true]').count()==1
 p.locator('.sprite').click();assert p.locator('.bubble').inner_text()
 p.screenshot(path=str(out/'mobile-companion.png'))
 for width in (360,390,430):
  p.set_viewport_size(dict(width=width,height=844))
  for i in range(5):
   p.locator('nav button').nth(i).click()
   assert p.evaluate('document.documentElement.scrollWidth')<=width,(width,i)
 p.locator('nav button').nth(2).click()
 p.get_by_text('Inizia',exact=True).click();p.clock.fast_forward(5000)
 p.wait_for_function("document.querySelector('.clock').textContent!=='25:00'")
 assert 1494<=sum(int(v)*m for v,m in zip(p.locator('.clock').inner_text().split(':'),(60,1)))<=1496
 p.get_by_text('Pausa',exact=True).click();p.wait_for_selector('button:has-text("Riprendi")');frozen=p.locator('.clock').inner_text();p.clock.fast_forward(10000)
 assert p.locator('.clock').inner_text()==frozen
 p.get_by_text('Riprendi',exact=True).click();p.clock.fast_forward(5000)
 p.wait_for_function("frozen=>document.querySelector('.clock').textContent!==frozen",arg=frozen)
 assert 1488<=sum(int(v)*m for v,m in zip(p.locator('.clock').inner_text().split(':'),(60,1)))<=1492
 p.get_by_label('Azzera timer').click()
 p.locator('nav button').nth(3).click()
 p.get_by_label('Passphrase',exact=True).fill('passphrase-di-prova-2026')
 p.get_by_text('Crea note cifrate',exact=True).click()
 p.wait_for_selector('.notes')
 p.get_by_label('Le tue note',exact=True).fill('NOTA-RISERVATA-DI-TEST')
 p.get_by_text('Salva note',exact=True).click()
 p.wait_for_function("document.querySelector('.panel .primary').textContent.includes('Salvate')")
 assert 'NOTA-RISERVATA' not in p.evaluate('JSON.stringify(localStorage)')
 p.get_by_text('Blocca',exact=True).click()
 p.get_by_label('Passphrase',exact=True).fill('passphrase-errata')
 p.get_by_text('Sblocca note',exact=True).click();p.wait_for_selector('[role=alert]')
 assert p.locator('.notes').count()==0
 p.get_by_label('Passphrase',exact=True).fill('passphrase-di-prova-2026')
 p.get_by_text('Sblocca note',exact=True).click();p.wait_for_selector('.notes')
 assert p.locator('.notes').input_value()=='NOTA-RISERVATA-DI-TEST'
 p.screenshot(path=str(out/'mobile-notes.png'))
 # Simulate a compatible provider response. This is not a real API/provider test.
 p.locator('nav button').nth(4).click()
 p.get_by_label('Nome del modello',exact=True).fill('test-model')
 p.get_by_label('Chiave API di sessione',exact=True).fill('test-key-not-a-secret')
 assert 'test-key-not-a-secret' not in p.evaluate('JSON.stringify(localStorage)')
 p.route('https://openrouter.ai/api/v1/chat/completions',lambda r:r.fulfill(json={'choices':[{'message':{'content':'Risposta controllata nel test mobile'}}]}))
 p.on('dialog',lambda dialog:dialog.accept())
 p.locator('nav button').nth(1).click()
 p.get_by_label('Messaggio',exact=True).fill('Una richiesta di test')
 p.get_by_label('Invia messaggio',exact=True).click()
 p.wait_for_selector('.message.assistant')
 assert 'Risposta controllata' in p.locator('.message.assistant').inner_text()
 p.screenshot(path=str(out/'mobile-chat-test.png'))
 # Verify the service worker really controls the app and serves its offline files.
 p.evaluate('navigator.serviceWorker.ready')
 p.reload()
 p.wait_for_function('navigator.serviceWorker.controller!==null')
 context.set_offline(True)
 p.reload();p.wait_for_selector('.pet-grid button')
 assert p.locator('.pet-grid button').count()==25
 p.locator('nav button').nth(3).click()
 p.get_by_label('Passphrase',exact=True).fill('passphrase-di-prova-2026');p.get_by_text('Sblocca note',exact=True).click();p.wait_for_selector('.notes')
 assert p.locator('.notes').input_value()=='NOTA-RISERVATA-DI-TEST'
 assert not errors,errors
 browser.close()
http.shutdown()
print('PASS: mobile UI 3 widths, 25 companions / single selection, timer pause/resume, encrypted notes / wrong passphrase / reload, session-only key, mocked chat, service-worker offline reload. No native or live AI test claimed.')
