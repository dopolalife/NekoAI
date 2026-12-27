"""Frontend integration checks with an explicit Tauri bridge test double.
Verifies UI behavior, not native windows, speech or live AI providers.
Run after npm run build with Playwright and Chromium installed.
"""
from playwright.sync_api import sync_playwright
from pathlib import Path
import threading, os, http.server
root = Path(__file__).resolve().parents[1]
screens = Path(os.environ.get('NEKO_TEST_OUTPUT', root / 'Tests' / 'captures')).resolve()
screens.mkdir(parents=True, exist_ok=True)
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args): pass
os.chdir(root / 'dist')
http = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Quiet)
threading.Thread(target=http.serve_forever, daemon=True).start()
bridge = """window.calls=[];window.modelState='ready';
window.__TAURI_INTERNALS__={metadata:{currentWindow:{label:'main'},currentWebview:{label:'main'}},transformCallback:()=>1,invoke:async(cmd,args)=>{
 if(cmd==='pets'){if(args.items.length>1)throw Error('multiple companions');window.active=args.items[0]?.p?.alias}
 if(cmd==='models'){if(window.modelState==='offline')throw Error('Ollama unreachable');return window.modelState==='missing'?[]:['qwen2.5:0.5b']}
 if(cmd==='chat'){window.calls.push(args);return 'Risposta di test: '+args.messages.at(-1).content}
 if(cmd==='native_voices'||cmd==='document_log')return [];
 if(cmd==='vault')return args.data===null?'':undefined;
 return false}}"""
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport=dict(width=990, height=700), reduced_motion='reduce')
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.add_init_script(bridge)
    page.goto('http://127.0.0.1:%s' % http.server_port)
    page.wait_for_selector('.tile')
    page.wait_for_selector('.ai-ready')
    assert page.locator('.panorama h2').inner_text() == 'Neko'
    assert page.locator('.tile').count() == 25
    page.screenshot(path=str(screens / 'app-companions.png'))
    for i in [1, 2, 24, 0]:
        page.locator('.tile').nth(i).click()
        page.wait_for_function("document.querySelector('.panorama h2').textContent===window.active")
        assert page.locator('.tile[aria-pressed=true]').count() == 1
    page.locator('.panorama .sky').click()
    assert page.locator('.quote').inner_text()
    page.get_by_label('Cerca personaggi', exact=True).fill('nonexistent')
    assert page.locator('.collection-empty').is_visible()
    page.get_by_text('Mostra tutti', exact=True).click()
    assert page.locator('.tile').count() == 25
    for i in range(6):
        page.locator('aside>button').nth(i).click()
        page.screenshot(path=str(screens / ('app-page%s.png' % i)))
        assert page.locator('main').evaluate('(m)=>m.scrollWidth<=m.clientWidth')
    for mode, css in [('missing','.ai-missing'), ('offline','.ai-offline'), ('ready','.ai-ready')]:
        page.evaluate('mode=>window.modelState=mode', mode)
        page.get_by_text('Rileva', exact=True).click()
        page.wait_for_selector(css)
    page.locator('aside>button').nth(1).click()
    composer = page.locator('.composer textarea')
    composer.fill('Prima richiesta')
    composer.press('Enter')
    page.wait_for_selector('.msg.assistant')
    page.locator('.msg.user button[title=Modifica]').click()
    assert page.locator('.editing-message').is_visible()
    composer.fill('Richiesta corretta')
    composer.press('Enter')
    page.wait_for_function('window.calls.length===2')
    assert page.evaluate('window.calls[1].messages') == [{'role':'user','content':'Richiesta corretta'}]
    page.wait_for_function("document.querySelector('.msg.assistant').textContent.includes('Richiesta corretta')")
    assert page.locator('.msg').count() == 2
    page.locator('button[title=Rigenera]').click()
    page.wait_for_function('window.calls.length===3')
    assert page.evaluate('window.calls[2].messages') == [{'role':'user','content':'Richiesta corretta'}]
    page.wait_for_selector('.streaming', state='hidden')
    page.screenshot(path=str(screens / 'app-chat.png'))
    for width in (750, 1280):
        page.set_viewport_size(dict(width=width, height=800))
        for i in range(6):
            page.locator('aside>button').nth(i).click()
            assert page.locator('main').evaluate('(m)=>m.scrollWidth<=m.clientWidth'), (width,i)
    assert not errors, errors
    browser.close()
http.shutdown()
print('PASS: 25 companions, single selection, empty search, 6 pages / 3 widths, actual model status, edit replacement, regeneration; no JS errors. Tauri bridge mocked.')
