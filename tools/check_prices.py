#!/usr/bin/env python3
"""BMG daily price check. Python 3 stdlib only, no paid services.

Reads data/sources.json, visits each part's product page (one request per
second, one attempt each, no retries), and writes:
  data/prices.json   current price / in-stock / checked-at / source / status per part
  data/history.json  compact daily history + lowest price seen per part

Status values: ok | unavailable | blocked
  ok          price was read from the page
  unavailable the page loaded (or 404'd) but no usable price was found
  blocked     the site refused automated requests (401/403/429/5xx, JS challenge)
We never try to get around a block. Blocked parts keep showing their MSRP on the site.

Usage: python3 tools/check_prices.py [--only id1,id2] [--no-write] [--delay 1.0]
"""
import json, re, sys, time, html, argparse, datetime, http.client, urllib.request, urllib.error
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

ROOT = __import__('pathlib').Path(__file__).resolve().parent.parent
UA = ('Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) '
      'Chrome/124.0.0.0 Safari/537.36')
CHALLENGE = re.compile(r'(Just a moment|Access (?:is temporarily restricted|Denied)|_Incapsula_|captcha-delivery|'
                       r'Attention Required|px-captcha|Request unsuccessful)', re.I)
HISTORY_DAYS = 180


class Blocked(Exception): pass
class Unavailable(Exception): pass


def fetch(url):
    req = urllib.request.Request(url, headers={
        'User-Agent': UA, 'Accept': 'text/html,application/xhtml+xml,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.9'})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            body = r.read().decode('utf-8', 'replace')
            if r.status == 202 and len(body) < 2000:
                raise Blocked('HTTP 202 challenge page')
            return body
    except urllib.error.HTTPError as e:
        if e.code in (401, 403, 407, 429) or e.code >= 500:
            raise Blocked(f'HTTP {e.code}')
        raise Unavailable(f'HTTP {e.code}')
    except (http.client.RemoteDisconnected, ConnectionResetError) as e:
        raise Blocked(f'connection refused by site: {type(e).__name__}')
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        raise Unavailable(f'network error: {e}')


def num(v):
    if v is None: return None
    if isinstance(v, (int, float)): return float(v)
    m = re.search(r'\d[\d,]*\.?\d*', str(v))
    return float(m.group(0).replace(',', '')) if m else None


def jsonld_products(h):
    out = []
    def walk(o):
        if isinstance(o, list):
            for x in o: walk(x)
        elif isinstance(o, dict):
            t = o.get('@type')
            if t == 'Product' or (isinstance(t, list) and 'Product' in t): out.append(o)
            for v in o.values():
                if isinstance(v, (list, dict)): walk(v)
    for m in re.finditer(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', h, re.S | re.I):
        try: walk(json.loads(m.group(1)))
        except Exception: pass
    return out


def offer_stock(av):
    if not av: return None
    av = str(av).lower()
    if 'instock' in av.replace(' ', '') or av.endswith('in stock'): return True
    if any(k in av for k in ('outofstock', 'out of stock', 'soldout', 'discontinued')): return False
    return None


def parse_jsonld(h):
    for p in jsonld_products(h):
        offers = p.get('offers')
        offers = offers if isinstance(offers, list) else [offers] if offers else []
        for o in offers:
            if not isinstance(o, dict): continue
            price = num(o.get('price') if o.get('price') is not None else o.get('lowPrice'))
            if price:
                return {'price': price, 'regular': None, 'in_stock': offer_stock(o.get('availability'))}
    return None


def meta(h, key):
    m = re.search(r'<meta[^>]+(?:property|name|itemprop)="%s"[^>]*content="([^"]*)"' % re.escape(key), h, re.I)
    if not m:
        m = re.search(r'<meta[^>]+content="([^"]*)"[^>]*(?:property|name|itemprop)="%s"' % re.escape(key), h, re.I)
    return m.group(1) if m else None


def parse_meta(h):
    price = num(meta(h, 'product:price:amount')) or num(meta(h, 'price'))
    if not price: return None
    regular = num(meta(h, 'og:price:standard_amount'))
    av = meta(h, 'og:availability') or meta(h, 'product:availability')
    m = re.search(r'itemprop="availability"[^>]*content="([^"]+)"', h)
    stock = offer_stock(av or (m.group(1) if m else None))
    return {'price': price, 'regular': regular, 'in_stock': stock}


def parse_magento_stock(h):
    m = re.search(r'class="stock (available|unavailable)"', h)
    return None if not m else m.group(1) == 'available'


def balanced(s, i):
    d = 0
    for j in range(i, len(s)):
        if s[j] == '{': d += 1
        elif s[j] == '}':
            d -= 1
            if d == 0: return s[i:j + 1]


def parse_bigcommerce(h, url):
    """BigCommerce: variant data in BCData (SureFire ?sku=), else meta/JSON-LD."""
    m = re.search(r'var BCData = (\{.*?\});\s*</script>', h, re.S)
    if m and 'sku=' in url:
        try:
            pa = json.loads(m.group(1))['product_attributes']
            pr = pa.get('price', {}).get('without_tax', {}).get('value')
            if pr:
                rrp = pa.get('price', {}).get('rrp_without_tax', {}).get('value')
                return {'price': float(pr), 'regular': float(rrp) if rrp else None, 'in_stock': bool(pa.get('instock'))}
        except Exception: pass
    return parse_meta(h) or parse_jsonld(h)


def parse_magento(h):
    r = parse_meta(h) or parse_jsonld(h)
    if not r: return None
    old = re.search(r'data-price-type="oldPrice"[^>]*data-price-amount="([\d.]+)"|data-price-amount="([\d.]+)"[^>]*data-price-type="oldPrice"', h)
    if old: r['regular'] = num(old.group(1) or old.group(2))
    st = parse_magento_stock(h)
    if st is not None: r['in_stock'] = st
    return r


def parse_aero(h, opts):
    pid = re.search(r'name="product" value="(\d+)"', h)
    sal = re.search(r'"id":%s,"name":"(?:[^"\\]|\\.)*","type":"(\w+)","is_salable":"(\d?)"' % (pid.group(1) if pid else 'x'), h)
    stock = None if not sal else sal.group(2) == '1'
    if opts:  # configurable product: pick the variant by option labels
        i = h.find('"attributes":{"')
        attrs = json.loads(balanced(h, i + len('"attributes":')))
        j = h.find('"optionPrices":')
        prices = json.loads(balanced(h, j + len('"optionPrices":')))
        ids = None
        for a in attrs.values():
            want = opts.get(a['code'])
            if want is None: continue
            opt = next((o for o in a['options'] if o['label'] == want), None)
            if not opt: raise Unavailable(f'option {want!r} not found')
            s = set(opt['products']); ids = s if ids is None else ids & s
        ids = sorted(ids or [])
        if not ids or ids[0] not in prices: raise Unavailable('variant not found')
        p = prices[ids[0]]
        return {'price': float(p['finalPrice']['amount']), 'regular': float(p['oldPrice']['amount']), 'in_stock': stock}
    r = parse_meta(h)
    if not r or not r['price']: return None
    r['in_stock'] = stock
    old = re.search(r'data-price-type="oldPrice"[^>]*data-price-amount="([\d.]+)"', h)
    if old: r['regular'] = num(old.group(1))
    return r


def parse_radian(h):
    """Radian shows list price + discount price for the default variant (AR15, black); JSON-LD can be another variant."""
    m = re.search(r'class="original-price">\$([\d,.]+)</span><span class="discount-price">\$([\d,.]+)</span>', h)
    r = parse_jsonld(h)
    if m:
        return {'price': num(m.group(2)), 'regular': num(m.group(1)), 'in_stock': r['in_stock'] if r else None}
    return r


def parse_woo(h):
    """WooCommerce: first main <p class="price"> amount (sale = <ins>, list = <del>)."""
    m = re.search(r'<p class="price[^"]*">(.*?)</p>', h, re.S)
    if not m: return None
    amts = [num(x) for x in re.findall(r'woocommerce-Price-amount[^>]*>.*?</span>\s*([\d,]+\.?\d*)', m.group(1), re.S)]
    if not amts: return None
    sale = re.search(r'<ins', m.group(1))
    st = re.search(r'class="stock (in-stock|out-of-stock)', h)
    return {'price': amts[-1] if sale else amts[0], 'regular': amts[0] if sale and len(amts) > 1 else None,
            'in_stock': None if not st else st.group(1) == 'in-stock'}


def parse_msrp_text(h):
    """Maker pages with no cart that print 'MSRP: $1234' in the product copy."""
    m = re.search(r'MSRP:?\s*(?:<[^>]+>\s*)*\$\s?([\d,]+(?:\.\d\d)?)', h)
    return {'price': num(m.group(1)), 'regular': None, 'in_stock': None} if m else None


def parse(url, h, opts):
    host = urlparse(url).hostname or ''
    if 'aeroprecisionusa.com' in host: r = parse_aero(h, opts)
    elif 'radianweapons.com' in host: r = parse_radian(h)
    elif 'bravocompanyusa.com' in host or 'surefire.com' in host: r = parse_bigcommerce(h, url)
    elif any(x in host for x in ('magpul.com', 'ballisticadvantage.com', 'vortexoptics.com')): r = parse_magento(h)
    else: r = parse_jsonld(h) or parse_magento(h) or parse_woo(h) or parse_msrp_text(h)
    if r and r['regular'] and abs(r['regular'] - r['price']) < 0.005: r['regular'] = None
    return r


def check(pid, src):
    url = src['url']
    out = {'url': url, 'checkedAt': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
           'price': None, 'regular': None, 'inStock': None, 'status': 'unavailable', 'note': None}
    try:
        h = fetch(url)
        r = parse(url, h, src.get('opts'))
        if r and r['price'] and r['price'] > 0:
            out.update(price=round(r['price'], 2), regular=round(r['regular'], 2) if r['regular'] else None,
                       inStock=r['in_stock'], status='ok')
        elif CHALLENGE.search(h[:6000]) or len(h) < 1500:
            out.update(status='blocked', note='challenge page')
        else:
            out.update(note='no price found on page')
    except Blocked as e:
        out.update(status='blocked', note=str(e))
    except Unavailable as e:
        out.update(note=str(e))
    except Exception as e:  # never let one part kill the run
        out.update(note=f'parse error: {type(e).__name__}: {e}')
    return out


def load_json(path, default):
    try: return json.loads(path.read_text())
    except Exception: return default


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--only'); ap.add_argument('--no-write', action='store_true')
    ap.add_argument('--delay', type=float, default=1.0)
    a = ap.parse_args()
    sources = load_json(ROOT / 'data/sources.json', {})['parts']
    only = set(a.only.split(',')) if a.only else None
    prev = load_json(ROOT / 'data/prices.json', {}).get('parts', {})
    hist = load_json(ROOT / 'data/history.json', {'parts': {}})
    today = datetime.datetime.now(ZoneInfo('America/Chicago')).strftime('%Y-%m-%d')
    parts, first = {}, True
    for pid, src in sources.items():
        if only and pid not in only:
            if pid in prev: parts[pid] = prev[pid]
            continue
        if src.get('track') is False:
            parts[pid] = {'url': src['url'], 'checkedAt': None, 'price': None, 'regular': None,
                          'inStock': None, 'status': 'unavailable', 'note': 'not tracked (no single comparable product)'}
            continue
        if not first: time.sleep(a.delay)
        first = False
        parts[pid] = r = check(pid, src)
        print(f"{pid:20s} {r['status']:11s} {str(r['price']):>8s} stock={r['inStock']} {r['note'] or ''}", flush=True)
        if r['status'] == 'ok':
            h = hist['parts'].setdefault(pid, {'days': [], 'low': None})
            if h['days'] and h['days'][-1][0] == today: h['days'][-1][1] = r['price']
            else: h['days'].append([today, r['price']])
            h['days'] = h['days'][-HISTORY_DAYS:]
            if h['low'] is None or r['price'] < h['low']['price']:
                h['low'] = {'price': r['price'], 'date': today}
    if a.no_write: return
    now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    (ROOT / 'data/prices.json').write_text(json.dumps({'generatedAt': now, 'parts': parts}, indent=1, sort_keys=True) + '\n')
    (ROOT / 'data/history.json').write_text(json.dumps(hist, separators=(',', ':'), sort_keys=True) + '\n')
    ok = sum(1 for p in parts.values() if p['status'] == 'ok')
    print(f'done: {ok}/{len(parts)} ok')


if __name__ == '__main__':
    main()
