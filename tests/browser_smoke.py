from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass


def check(browser, base):
    page=browser.new_page(viewport={'width':390,'height':844})
    page.goto(base)
    page.set_viewport_size({'width':320,'height':800})
    search=page.locator('input[type=search]')
    search.fill('Spring Financial')
    assert 'no finding of wrongdoing' in page.locator('#spring-financial summary').inner_text()
    search.fill('A-448-26')
    assert 'Appeal filed' in page.locator('#rogers-infinite summary').inner_text()
    page.locator('input[type=search]').fill('overage')
    rogers=page.locator('#rogers-infinite')
    assert page.locator('[data-case]:visible').count()==1
    rogers.locator('summary').click()
    assert rogers.get_by_text('What happened',exact=True).is_visible()
    assert 'refund' in rogers.inner_text()
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    rogers.locator('.more').click()
    assert page.url.endswith('/cases/rogers-infinite/')
    assert 'corrective notice' in page.locator('main').inner_text()
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    page.get_by_text('Find this entry in the search list').click()
    page.wait_for_selector('#rogers-infinite details[open]')
    page.locator('input[type=search]').fill('Cineplex')
    page.wait_for_url(lambda url: 'q=Cineplex' in url and '#' not in url)
    assert page.locator('[data-case]:visible').count()==1
    assert 'Cineplex' in page.locator('[data-case]:visible').inner_text()
    page.reload()
    assert page.locator('input[type=search]').input_value()=='Cineplex'
    page.locator('select[name=stage]').select_option('Agreement')
    assert page.locator('#empty').is_visible()
    page.get_by_role('button',name='Clear filters').click()
    page.wait_for_function("!document.querySelector('input').value && !document.querySelector('#empty').checkVisibility()")
    count=page.locator('[data-case]').count()
    assert count==page.locator('[data-case]:visible').count()
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    page.locator('#spring-financial .compare').click()
    search.fill('overage')
    page.locator('#rogers-infinite .compare').click()
    page.reload()
    assert search.input_value()=='overage'
    assert page.locator('#selections .case-meta span').all_text_contents()==['Investigation','Appeal filed']
    page.locator('#selections summary').last.click()
    assert 'refund' in page.locator('#selections details[open]').inner_text()
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    page.locator('#clear-pair').click()
    assert 'compare=' not in page.url and 'q=overage' in page.url
    page.get_by_role('link',name='The Cineplex booking fee timeline',exact=True).click()
    assert page.locator('.timeline li').count()==5
    page.close()
    basic=browser.new_page(java_script_enabled=False)
    basic.goto(base)
    assert basic.locator('[data-case]:visible').count()==count
    basic.locator('#old-navy-gap summary').click()
    assert 'written answers' in basic.locator('#old-navy-gap').inner_text()
    basic.locator('#old-navy-gap .more').click()
    assert basic.url.endswith('/cases/old-navy-gap/')
    basic.close()


if __name__=='__main__':
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(ROOT/'dist')))
    Thread(target=server.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH'))
            check(browser,os.getenv('CHECK_URL') or f'http://127.0.0.1:{server.server_port}/')
            browser.close()
        print('Verified search, filters, reload, mobile width, timeline and JavaScript-free records.')
    finally:
        server.shutdown()
