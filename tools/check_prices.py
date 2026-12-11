#!/usr/bin/env python3
"""BMG daily price check. Python 3 stdlib only, no paid services, no API keys.

Reads data/sources.json and, for each part, checks
  1. the baseline link (sources.json "url", always checked and kept),
  2. any extra hand-written links (sources.json "links": [{retailer, url, opts?}]),
  3. up to 5 cached "candidate" offers found at other retailers (data/offers-candidates.json),
and each day looks for new candidates for a rotating slice of parts (tools/discover.py: a store's own public
search page, only where its robots.txt allows it, matched strictly by manufacturer part number).
One attempt per URL, no retries. At most one request per second to any one host.
Writes:
  data/prices.json   per part: best offer in the old top-level fields (price/regular/inStock/checkedAt/status/url)
                     plus "offers" (one entry per retailer) when a part has more than one
  data/history.json  compact daily history (lowest in-stock price) + lowest price seen per part
  data/offers-candidates.json  discovery cache (MPN per part, candidate URLs, misses)

Status values: ok | unavailable | blocked
  ok          price was read from the page
  unavailable the page loaded (or 404'd) but no usable price was found
  blocked     the site refused automated requests (401/403/429/5xx, JS challenge)
We never try to get around a block. Blocked parts keep showing their MSRP on the site.

Usage: python3 tools/check_prices.py [--only id1,id2] [--no-write] [--delay 1.0] [--max-minutes 22] [--discover 24 | --no-discover]
"""
import json, re, sys, time, html, argparse, datetime, http.client, urllib.request, urllib.error
from urllib.parse import urlparse, quote_plus
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent))
import discover as D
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


def now_iso():
    return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def check_url(url, opts=None, ident=None):
    """One attempt at one URL. ident = (part, mpn, sku_prefix) makes it a strict-identity check (discovered offers);
    without it the page is read like the baseline link (and its MPN is harvested for discovery)."""
    out = {'url': url, 'checkedAt': now_iso(), 'price': None, 'regular': None, 'inStock': None, 'status': 'unavailable', 'note': None}
    try:
        h = fetch(url)
        if ident:
            r, why = D.identify(h, ident[0], ident[1], ident[2], num, offer_stock)
        else:
            r, why = parse(url, h, opts), None
            out['_mpn'] = D.harvest_mpn(h)
        if r and r['price'] and r['price'] > 0:
            if r.get('regular') and abs(r['regular'] - r['price']) < 0.005: r['regular'] = None
            out.update(price=round(r['price'], 2), regular=round(r['regular'], 2) if r.get('regular') else None,
                       inStock=r['in_stock'], status='ok')
        elif CHALLENGE.search(h[:6000]) or len(h) < 1500:
            out.update(status='blocked', note='challenge page')
        else:
            out.update(note=('rejected: ' + why) if why else 'no price found on page')
    except Blocked as e:
        out.update(status='blocked', note=str(e))
    except Unavailable as e:
        out.update(note=str(e))
    except Exception as e:  # never let one part kill the run
        out.update(note=f'parse error: {type(e).__name__}: {e}')
    return out


def check(pid, src):   # old single-link entry point, kept for compatibility
    r = check_url(src['url'], src.get('opts')); r.pop('_mpn', None); return r


def load_json(path, default):
    try: return json.loads(path.read_text())
    except Exception: return default


def source_links(src):
    """Old format (url [+ opts]) and new format (links: [{retailer, url, opts?}]) both read; the first link is the baseline."""
    links = src.get('links')
    if not links: links = [{'url': src['url'], 'opts': src.get('opts')}]
    else: links = [dict(l) for l in links]
    if links[0]['url'] != src['url'] and src.get('url'): links.insert(0, {'url': src['url'], 'opts': src.get('opts')})
    out, seen = [], set()
    for i, l in enumerate(links):
        if not l.get('url') or l['url'] in seen: continue
        seen.add(l['url'])
        out.append({'retailer': l.get('retailer') or D.retailer_name(l['url']), 'url': l['url'], 'opts': l.get('opts') or (src.get('opts') if i == 0 else None), 'baseline': i == 0})
    return out


def pick_best(offers):
    """Lowest in-stock ok price; if nothing in stock, the lowest ok price (same as the old single-offer behaviour)."""
    ok = [o for o in offers if o['status'] == 'ok' and o['price']]
    pool = [o for o in ok if o['inStock'] is not False] or ok
    return min(pool, key=lambda o: o['price']) if pool else None


def part_entry(offers):
    """prices.json entry: old top-level fields = best offer (or the baseline's state when nothing is ok), plus offers[] if >1."""
    best = pick_best(offers)
    src = best or offers[0]
    e = {k: src.get(k) for k in ('url', 'checkedAt', 'price', 'regular', 'inStock', 'status', 'note')}
    if len(offers) > 1:
        e['offers'] = sorted(offers, key=lambda o: (o is not best, not o.get('baseline'), o['price'] if o['price'] else 1e9))
        if best: e['bestRetailer'] = best['retailer']
    return e


def to_offer(res, retailer, baseline=False):
    o = {'retailer': retailer, 'url': res['url'], 'price': res['price'], 'regular': res['regular'], 'inStock': res['inStock'],
         'checkedAt': res['checkedAt'], 'status': res['status'], 'note': res['note']}
    if baseline: o['baseline'] = True
    return o


class Pacer:
    """At most one request per `gap` seconds to any one host, plus a tiny global gap. One request in flight at a time."""
    def __init__(self, gap, gap_all=0.25):
        self.gap, self.gap_all, self.last, self.last_any, self.n = gap, gap_all, {}, 0.0, 0
    def ready_in(self, host):
        now = time.time()
        return max(0.0, self.last.get(host, 0) + self.gap - now, self.last_any + self.gap_all - now)
    def go(self, host):
        w = self.ready_in(host)
        if w > 0: time.sleep(w)
        self.last[host] = self.last_any = time.time(); self.n += 1


def host_of(url): return (urlparse(url).hostname or '').lower()


def run_tasks(tasks, pacer, deadline):
    """tasks: list of (host, fn). Picks the first task whose host is ready so different stores overlap their waits."""
    pending = list(tasks)
    while pending and time.time() < deadline:
        best_i, best_w = 0, 1e9
        for i, (host, _) in enumerate(pending):
            w = pacer.ready_in(host)
            if w < best_w: best_i, best_w = i, w
            if w == 0: break
        host, fn = pending.pop(best_i)
        pacer.go(host); fn()
    return pending     # anything left was not reached before the deadline


def robots_rules(host, cache):
    if host in cache: return cache[host]
    rules = None
    try:
        req = urllib.request.Request(f'https://{host}/robots.txt', headers={'User-Agent': UA})
        with urllib.request.urlopen(req, timeout=20) as r: rules = D.parse_robots(r.read().decode('utf-8', 'replace'))
    except urllib.error.HTTPError as e:
        rules = [] if e.code == 404 else None      # no robots.txt = no rules; anything else = do not query this store
    except Exception: rules = None
    cache[host] = rules
    return rules


def discover_part(pid, part, mpn, retailers, cpart, pacer, state, deadline, today):
    """Look for this part at each enabled retailer. Returns True when it ran to the end (not cut by the deadline)."""
    known = {c['url'] for c in cpart['cands']}
    have = {c['retailer'] for c in cpart['cands']}
    for r in retailers:
        if time.time() > deadline: return False
        if r['id'] in state['off'] or r['id'] in have: continue
        if cpart['misses'].get(r['id'], '') > (datetime.date.fromisoformat(today) - datetime.timedelta(days=MISS_DAYS)).isoformat(): continue
        q = r['search'].replace('{q}', quote_plus(mpn))
        pacer.go(r['host'])
        try:
            h = fetch(q); state['reqs'] += 1
        except Blocked as e:
            state['blocks'][r['id']] = state['blocks'].get(r['id'], 0) + 1
            state['notes'][r['id']] = f'blocked ({e})'
            if state['blocks'][r['id']] >= 3: state['off'].add(r['id'])
            continue
        except Unavailable as e:
            state['notes'][r['id']] = f'search failed ({e})'; continue
        if CHALLENGE.search(h[:6000]) and len(h) < 20000:
            state['blocks'][r['id']] = state['blocks'].get(r['id'], 0) + 1; state['notes'][r['id']] = 'blocked (challenge page)'
            if state['blocks'][r['id']] >= 3: state['off'].add(r['id'])
            continue
        links = D.rank_links([u for u in D.result_links(h, r, 10) if u not in known and D.link_plausible(u, part, mpn)], mpn)[:3]
        found = None
        for u in links:
            pacer.go(r['host'])
            res = check_url(u, None, (part, mpn, r.get('skuPrefix', ''))); state['reqs'] += 1
            if res['status'] == 'ok': found = res; break
        if found:
            cpart['cands'].append({'retailer': r['id'], 'name': r['name'], 'url': found['url'], 'since': today, 'fails': 0})
            known.add(found['url']); have.add(r['id']); state['res'][found['url']] = found
            print(f"  + {pid}: {r['name']} {found['price']}", flush=True)
        else:
            cpart['misses'][r['id']] = today
    return True


MISS_DAYS = 30       # after a retailer search finds nothing for a part, don't ask again for this many days
MAX_CANDS = 5        # cached candidate offers per part (plus the baseline link)
DROP_AFTER = 5       # a cached candidate that fails (page gone / no longer matches) this many days in a row is dropped


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--only'); ap.add_argument('--no-write', action='store_true')
    ap.add_argument('--delay', type=float, default=1.0, help='minimum seconds between requests to the same host')
    ap.add_argument('--max-minutes', type=float, default=22, help='stop starting new requests after this long (the workflow cap is higher)')
    ap.add_argument('--discover', type=int, default=24, help='parts to search other retailers for today')
    ap.add_argument('--no-discover', action='store_true')
    a = ap.parse_args()
    t0 = time.time(); deadline = t0 + a.max_minutes * 60
    sources = load_json(ROOT / 'data/sources.json', {})['parts']
    only = set(a.only.split(',')) if a.only else None
    prev = load_json(ROOT / 'data/prices.json', {}).get('parts', {})
    hist = load_json(ROOT / 'data/history.json', {'parts': {}})
    cache = load_json(ROOT / 'data/offers-candidates.json', {})
    cache.setdefault('parts', {}); cache.setdefault('retailers', {})
    catalog = D.load_catalog(ROOT / 'src/template.html') if (ROOT / 'src/template.html').exists() else {}
    retailers = [r for r in load_json(ROOT / 'data/retailers.json', {'retailers': []})['retailers'] if r.get('enabled')]
    today = datetime.datetime.now(ZoneInfo('America/Chicago')).strftime('%Y-%m-%d')
    pacer = Pacer(a.delay)

    def prev_offers(pid):
        e = prev.get(pid) or {}
        if e.get('offers'): return {o['url']: o for o in e['offers']}
        if e.get('url') and e.get('checkedAt'): return {e['url']: to_offer(e, D.retailer_name(e['url']), True)}
        return {}

    parts, plans, fresh, results = {}, {}, set(), {}
    tasks = []
    for pid, src in sources.items():
        if only and pid not in only:
            if pid in prev: parts[pid] = prev[pid]
            continue
        if src.get('track') is False:
            parts[pid] = {'url': src['url'], 'checkedAt': None, 'price': None, 'regular': None,
                          'inStock': None, 'status': 'unavailable', 'note': 'not tracked (no single comparable product)'}
            continue
        links = source_links(src)
        cpart = cache['parts'].setdefault(pid, {'mpn': None, 'cands': [], 'misses': {}, 'discoveredAt': None})
        cpart.setdefault('cands', []); cpart.setdefault('misses', {})
        if src.get('mpn'): cpart['mpn'] = src['mpn']
        plans[pid] = links
        results[pid] = {}
        for l in links:
            tasks.append((prev_offers(pid).get(l['url'], {}).get('checkedAt') or '', host_of(l['url']),
                          (lambda pid=pid, l=l: results[pid].__setitem__(l['url'], ('link', l, check_url(l['url'], l.get('opts')))))))
        for c in cpart['cands']:
            if c['url'] in {l['url'] for l in links}: continue
            ident = (catalog.get(pid), cpart['mpn'], next((r.get('skuPrefix', '') for r in retailers if r['id'] == c['retailer']), '')) if catalog.get(pid) and cpart['mpn'] else None
            if not ident: continue
            tasks.append((prev_offers(pid).get(c['url'], {}).get('checkedAt') or '', host_of(c['url']),
                          (lambda pid=pid, c=c, ident=ident: results[pid].__setitem__(c['url'], ('cand', c, check_url(c['url'], None, ident))))))
    tasks.sort(key=lambda t: t[0])          # least recently checked first, so a cut-off run never starves the same parts
    total = len(tasks)
    left = run_tasks([(h, f) for _, h, f in tasks], pacer, deadline)
    print(f'checked {total - len(left)}/{total} URLs in {time.time() - t0:.0f}s' + (f'; STOPPED EARLY, {len(left)} URLs keep their previous data' if left else ''), flush=True)

    for pid, links in plans.items():
        cpart = cache['parts'][pid]
        old = prev_offers(pid)
        offers, got_fresh = [], False
        for l in links:
            r = results[pid].get(l['url'])
            if r:
                res = r[2]; got_fresh = True
                if l['baseline'] and res.get('_mpn') and not cpart['mpn']: cpart['mpn'] = res['_mpn']
                res.pop('_mpn', None)
                offers.append(to_offer(res, l['retailer'], l['baseline']))
            elif l['url'] in old:
                o = dict(old[l['url']]); o['retailer'] = l['retailer']
                if l['baseline']: o['baseline'] = True
                offers.append(o)
            else:
                offers.append(to_offer({'url': l['url'], 'checkedAt': None, 'price': None, 'regular': None, 'inStock': None, 'status': 'unavailable', 'note': 'not checked yet'}, l['retailer'], l['baseline']))
        keep = []
        for c in cpart['cands']:
            r = results[pid].get(c['url'])
            if r:
                res = r[2]; got_fresh = True
                c['fails'] = c.get('fails', 0) + 1 if res['status'] == 'unavailable' else 0 if res['status'] == 'ok' else c.get('fails', 0)
                if c['fails'] >= DROP_AFTER: print(f"  - dropped {pid} {c['name']}: {res['note']}", flush=True); continue
                c['price'] = res['price'] if res['status'] == 'ok' else c.get('price')
                offers.append(to_offer(res, c['name']))
            elif c['url'] in old:
                o = dict(old[c['url']]); o['retailer'] = c['name']; offers.append(o)
            else: continue
            keep.append(c)
        keep.sort(key=lambda c: (c.get('price') is None, c.get('price') or 0))
        cpart['cands'] = keep[:MAX_CANDS]
        parts[pid] = e = part_entry(offers)
        if got_fresh: fresh.add(pid)
        if got_fresh and e['status'] == 'ok':
            h = hist['parts'].setdefault(pid, {'days': [], 'low': None})
            if h['days'] and h['days'][-1][0] == today: h['days'][-1][1] = e['price']
            else: h['days'].append([today, e['price']])
            h['days'] = h['days'][-HISTORY_DAYS:]
            if h['low'] is None or e['price'] < h['low']['price']:
                h['low'] = {'price': e['price'], 'date': today}
        n = len(e.get('offers', [])) or 1
        print(f"{pid:20s} {e['status']:11s} {str(e['price']):>8s} stock={e['inStock']} offers={n} {e['note'] or ''}", flush=True)

    # ---- discovery: a rotating slice of parts, only while there is time left
    state = {'off': set(), 'blocks': {}, 'notes': {}, 'reqs': 0, 'res': {}}
    if not a.no_discover and not left and a.discover > 0 and retailers:
        rcache = {}
        usable = []
        for r in retailers:
            rules = robots_rules(r['host'], rcache); time.sleep(0.5)
            path = '/' + r['search'].split(r['host'], 1)[1].lstrip('/') if r['host'] in r['search'] else '/'
            path = path.replace('{q}', 'MAG557')
            if rules is None: state['notes'][r['id']] = 'robots.txt unreadable, skipped'
            elif not D.robots_allows(rules, path): state['notes'][r['id']] = 'robots.txt disallows its search page, skipped'
            else: usable.append(r)
        todo = sorted((pid for pid in plans if cache['parts'][pid].get('mpn') and catalog.get(pid)),
                      key=lambda pid: cache['parts'][pid].get('discoveredAt') or '')[:a.discover]
        done = 0
        for pid in todo:
            if time.time() > deadline - 60: break
            cpart = cache['parts'][pid]
            if discover_part(pid, catalog[pid], cpart['mpn'], usable, cpart, pacer, state, deadline - 60, today):
                cpart['discoveredAt'] = today; done += 1
        # newly found candidates get their first reading now, so they show up today
        newc = [(pid, c) for pid in todo for c in cache['parts'][pid]['cands'] if c['url'] not in results.get(pid, {}) and c['url'] not in prev_offers(pid)]
        for pid, c in newc:
            if time.time() > deadline: break
            ident = (catalog[pid], cache['parts'][pid]['mpn'], next((r.get('skuPrefix', '') for r in retailers if r['id'] == c['retailer']), ''))
            res = state['res'].get(c['url'])         # read when it was found, no second request
            if res is None: pacer.go(host_of(c['url'])); res = check_url(c['url'], None, ident)
            results[pid][c['url']] = ('cand', c, res)
            fresh.add(pid)
            offs = [o for o in parts[pid].get('offers', [])] or [to_offer(parts[pid], D.retailer_name(parts[pid]['url']), True)]
            offs.append(to_offer(res, c['name'])); c['price'] = res['price']
            parts[pid] = part_entry(offs)
            e = parts[pid]
            if e['status'] == 'ok':
                h = hist['parts'].setdefault(pid, {'days': [], 'low': None})
                if h['days'] and h['days'][-1][0] == today: h['days'][-1][1] = e['price']
                else: h['days'].append([today, e['price']])
                if h['low'] is None or e['price'] < h['low']['price']: h['low'] = {'price': e['price'], 'date': today}
        print(f"discovery: {done}/{len(todo)} parts searched at {len(usable)} stores ({state['reqs']} requests)", flush=True)
        for rid, note in state['notes'].items(): print(f'  store {rid}: {note}', flush=True)
        for r in retailers:
            cache['retailers'][r['id']] = {'checkedAt': now_iso(), 'note': state['notes'].get(r['id']) or ('ok' if r in usable else 'skipped')}
    elif not a.no_discover and left:
        print('discovery skipped: ran out of time on the regular checks', flush=True)

    if a.no_write: return
    (ROOT / 'data/prices.json').write_text(json.dumps({'generatedAt': now_iso(), 'parts': parts}, indent=1, sort_keys=True) + '\n')
    (ROOT / 'data/history.json').write_text(json.dumps(hist, separators=(',', ':'), sort_keys=True) + '\n')
    cache['generatedAt'] = now_iso()
    (ROOT / 'data/offers-candidates.json').write_text(json.dumps(cache, indent=1, sort_keys=True) + '\n')
    ok = sum(1 for p in parts.values() if p['status'] == 'ok')
    multi = sum(1 for p in parts.values() if len([o for o in p.get('offers', []) if o['status'] == 'ok']) >= 2)
    print(f'done: {ok}/{len(parts)} ok, {multi} parts with 2+ live offers, {pacer.n} requests, {time.time() - t0:.0f}s')


if __name__ == '__main__':
    main()
