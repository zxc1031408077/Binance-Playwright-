from playwright.sync_api import sync_playwright
from pathlib import Path
import time
import argparse
import sys


def parse_args():
  p = argparse.ArgumentParser(description='快速取消關注（UI 自動化） — 不要把 auth.json 加入版本庫')
  p.add_argument('--url', required=True, help='要取消關注的頁面 URL（例如 Binance Following 列表）')
  p.add_argument('--storage', default='auth.json', help='Playwright storage_state 檔名（預設：auth.json）')
  p.add_argument('--headless', action='store_true', help='以無頭模式執行（預設為可見）')
  return p.parse_args()


JS_CLICK_ONE = r"""
async () => {
  function textOf(e){return (e.innerText||e.textContent||'').trim();}
  const targets = [/關注中/, /已關注/, /取消關注/, /Unfollow/i, /Following/i, /取消/];

  const els = Array.from(document.querySelectorAll('button')).filter(e=>{
    const t = textOf(e);
    return targets.some(rx=>rx.test(t));
  });
  if(!els.length) return {done:true};

  // click first visible candidate
  let clicked = false;
  for(const e of els){
    const r = e.getBoundingClientRect();
    if(r.width>0 && r.height>0){ try{ e.click(); clicked=true; break;}catch{} }
  }
  if(!clicked) return {done:false, clicked:false};

  // try to click confirm quickly (poll up to 1200ms)
  const confRx = [/確定/, /確認/, /Confirm/i, /Yes/i];
  const end = Date.now()+1200;
  while(Date.now()<end){
    const conf = Array.from(document.querySelectorAll('button')).find(b=>{
      const t=textOf(b); return confRx.some(rx=>rx.test(t));
    });
    if(conf){ try{ conf.click(); return {done:false, clicked:true, confirmed:true}; }catch{} }
    await new Promise(r=>setTimeout(r,80));
  }
  return {done:false, clicked:true, confirmed:false};
}
"""


def main():
  args = parse_args()
  URL = args.url
  STORAGE = args.storage
  with sync_playwright() as p:
    browser = p.chromium.launch(headless=args.headless)
    if Path(STORAGE).exists():
      context = browser.new_context(storage_state=STORAGE)
    else:
      context = browser.new_context()
    context.on('dialog', lambda d: d.accept())
    page = context.new_page()
    print('使用 storage_state:', Path(STORAGE).exists())
    page.goto(URL)
    try:
      page.wait_for_load_state("networkidle", timeout=10000)
    except Exception:
      pass
    # initial scrolls to trigger lazy loading
    for i in range(6):
      page.evaluate('window.scrollBy(0, window.innerHeight)')
      time.sleep(0.6)
    print('頁面已載入並完成初始滾動')

    total = 0
    idle_rounds = 0
    while True:
      res = page.evaluate(JS_CLICK_ONE)
      if isinstance(res, dict):
        if res.get('done'):
          break
        if res.get('clicked'):
          total += 1
          idle_rounds = 0
          # very short pause to let DOM update
          print('已取消：', total, '（confirmed=' + str(res.get('confirmed')) + '）')
          time.sleep(0.12)
        else:
          idle_rounds += 1
      else:
        idle_rounds += 1

      if idle_rounds>=10:
        # try scroll to load more
        page.evaluate('window.scrollBy(0, window.innerHeight)')
        time.sleep(0.5)
        idle_rounds = 0

    print('完成（快速模式）。總共嘗試取消：', total)
    browser.close()


if __name__ == '__main__':
    main()
