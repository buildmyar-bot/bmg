"""Offer discovery helpers for BMG price tracking (stdlib only, no paid services, no API keys).

Used by tools/check_prices.py. What lives here:
  * the retailer list (data/retailers.json) and a robots.txt check, so we only query a store's own public
    search page when its robots.txt allows it
  * MPN harvesting from a part's baseline page
  * strict product identity: a candidate page only counts when its own structured data carries the same
    manufacturer part number (MPN/SKU) as the part, from the same brand, and is not a multi-pack
We never try to get around a block: a 401/403/429/challenge simply marks that store blocked for the run.
"""
import json, re, html, urllib.request, urllib.error, time
from urllib.parse import urlparse, quote_plus, urljoin

ALIASES = {'bcm': ['bcm', 'bravo company', 'bravo'], 'dd': ['daniel defense'], 'kak': ['kak'], 'aero': ['aero'],
           'sf': ['surefire'], 'ba': ['ballistic advantage'], 'kac': ['knight', 'kac'], 'geissele': ['geissele']}
PACK = re.compile(r'(\b\d+[\s-]*(?:pack|pk|count|ct)\b|\bbundle\b|\bcombo\b|\bcase of\b|\bkit\b)', re.I)

# nice display names for the stores a part's own baseline link points at
HOST_NAMES = {
    'bravocompanyusa.com': 'Bravo Company USA', 'www.aeroprecisionusa.com': 'Aero Precision', 'magpul.com': 'Magpul',
    'www.surefire.com': 'SureFire', 'kakindustry.com': 'KAK Industry', 'www.knightarmco.com': "Knight's Armament",
    'vortexoptics.com': 'Vortex Optics', 'geissele.com': 'Geissele', 'danieldefense.com': 'Daniel Defense',
    'www.holosun.com': 'Holosun', 'arisakadefense.com': 'Arisaka Defense', 'www.ballisticadvantage.com': 'Ballistic Advantage',
    'unitytactical.com': 'Unity Tactical', 'vltor.com': 'VLTOR', 'palmettostatearmory.com': 'Palmetto State Armory',
    'radianweapons.com': 'Radian Weapons', 'deadairsilencers.com': 'Dead Air', 'www.ruggedsuppressors.com': 'Rugged',
    'huxwrx.com': 'HUXWRX', 'www.bauer-precision.com': 'Bauer Precision', 'aimpoint.us': 'Aimpoint', 'www.silencershop.com': 'Silencer Shop',
    'www.forwardcontrolsdesign.com': 'Forward Controls Design', 'scalarworks.com': 'Scalarworks', 'blueforcegear.com': 'Blue Force Gear',
    'suparms.com': 'SUPARMS', 'slrrifleworks.com': 'SLR Rifleworks', 'www.sportsmans.com': "Sportsman's Warehouse",
    'www.at3tactical.com': 'AT3 Tactical', 'www.targetsportsusa.com': 'Target Sports USA',
    'www.bigtexordnance.com': 'Big Tex Ordnance',
    'ar15discounts.com': 'AR15Discounts',
    'www.rooftopdefense.com': 'Rooftop Defense',
    'www.wingtactical.com': 'Wing Tactical',
    'www.capitolarmory.com': 'Capitol Armory',
    'freedomtrading.com': 'Freedom Trading',
    'www.freedomtrading.com': 'Freedom Trading',
    'bevanballisticsolutions.com': 'Bevan Ballistic',
    'www.righttobear.com': 'Right To Bear',
    'www.weaponoutfitters.com': 'Weapon Outfitters',
    'charliescustomclones.com': "Charlie's Custom Clones",
    'www.milehighshooting.com': 'Mile High Shooting',
    'www.primaryarms.com': 'Primary Arms',
    'www.sportsmansoutdoorsuperstore.com': "Sportsman's Outdoor Superstore",
    'www.cheaperthandirt.com': 'Cheaper Than Dirt',
    'sgammo.com': 'SGAmmo',
    'www.sgammo.com': 'SGAmmo',
}


def retailer_name(url):
    host = (urlparse(url).hostname or '').lower()
    if host in HOST_NAMES: return HOST_NAMES[host]
    h = host[4:] if host.startswith('www.') else host
    return h.rsplit('.', 1)[0].replace('-', ' ').title() if h else 'Store'


def norm(s):
    return re.sub(r'[^A-Z0-9]', '', str(s or '').upper())


def load_catalog(template_path):
    """id -> {brand, name, price} from the part catalog inside src/template.html."""
    out = {}
    t = __import__('pathlib').Path(template_path).read_text(encoding='utf-8')
    for m in re.finditer(r"\{id:'([^']+)',\s*brand:'((?:[^'\\]|\\.)*)',\s*name:'((?:[^'\\]|\\.)*)',\s*price:([\d.]+)", t):
        out[m.group(1)] = {'brand': m.group(2).replace("\\'", "'"), 'name': m.group(3).replace("\\'", "'"), 'price': float(m.group(4))}
    return out


# ------------------------------------------------------------------ robots.txt
def parse_robots(text):
    """Rules (allow/disallow patterns) that apply to User-agent: *. Supports * and $ wildcards."""
    rules, applies, seen_rule = [], False, False
    for raw in text.splitlines():
        line = raw.split('#', 1)[0].strip()
        if ':' not in line: continue
        k, v = [x.strip() for x in line.split(':', 1)]
        k = k.lower()
        if k == 'user-agent':
            if seen_rule: applies, seen_rule = False, False
            if v == '*': applies = True
        elif k in ('allow', 'disallow'):
            seen_rule = True
            if applies and v: rules.append((k == 'allow', v))
    return rules


def robots_allows(rules, path_and_query):
    best = None
    for allow, pat in rules:
        rx = '^' + re.escape(pat).replace(r'\*', '.*').replace(r'\$', '$')
        if re.match(rx, path_and_query):
            if best is None or len(pat) > len(best[1]) or (len(pat) == len(best[1]) and allow): best = (allow, pat)
    return True if best is None else best[0]


# ------------------------------------------------------------------ identity
def jsonld_nodes(h):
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


def looks_like_mpn(s):
    s = str(s or '').strip()
    return 4 <= len(s) <= 32 and re.search(r'[A-Za-z]', s) and re.search(r'\d', s) and not re.search(r'\s', s)


def harvest_mpn(h):
    """Manufacturer part number from a product page (structured data first, then a visible SKU/MPN label)."""
    for p in jsonld_nodes(h):
        for k in ('mpn', 'sku'):
            if looks_like_mpn(p.get(k)): return str(p[k]).strip()
    for pat in (r'itemprop="(?:mpn|sku)"[^>]*content="([^"]+)"', r'content="([^"]+)"[^>]*itemprop="(?:mpn|sku)"',
                r'itemprop="(?:mpn|sku)"[^>]*>\s*([A-Za-z0-9][A-Za-z0-9._-]{3,30})\s*<',
                r'(?:MFR|MPN|Mfr\.?|Model)\s*(?:#|No\.?|Number)?\s*:?\s*(?:<[^>]+>\s*)*([A-Z0-9][A-Z0-9._-]{3,30})\b',
                r'\bSKU\s*:?\s*(?:<[^>]+>\s*)*([A-Za-z0-9][A-Za-z0-9._-]{3,30})\b'):
        m = re.search(pat, h)
        if m and looks_like_mpn(html.unescape(m.group(1))): return html.unescape(m.group(1)).strip()
    return None


def id_match(cand_id, mpn, sku_prefix=''):
    c, m = norm(cand_id), norm(mpn)
    if not c or not m: return False
    if sku_prefix and c.startswith(norm(sku_prefix)): c = c[len(norm(sku_prefix)):]
    return c == m or c == m + 'BLK'      # a plain "-BLK" (black) variant of a base number is the same default part


def brand_ok(brand, text):
    t = (text or '').lower()
    first = re.split(r'[\s/]+', brand.lower().strip())[0] if brand else ''
    keys = ALIASES.get(first, []) + ([first] if first else [])
    return any(k in t for k in keys)


def offer_of(node):
    offers = node.get('offers'); offers = offers if isinstance(offers, list) else [offers] if offers else []
    for o in offers:
        if not isinstance(o, dict): continue
        if o.get('@type') == 'AggregateOffer' and o.get('lowPrice') != o.get('highPrice'): return None, 'multiple variants on the page'
        return o, None
    return None, 'no offer'


def identify(h, part, mpn, sku_prefix='', num=None, offer_stock=None):
    """Strict match of a retailer page to a part. Returns (result_dict | None, reason)."""
    if not mpn: return None, 'no MPN known for this part'
    for node in jsonld_nodes(h):
        offs = node.get('offers'); offs = offs if isinstance(offs, list) else [offs] if offs else []
        ids = [node.get('mpn'), node.get('sku')] + [o.get('sku') for o in offs if isinstance(o, dict)]
        if not any(id_match(i, mpn, sku_prefix) for i in ids if i): continue
        b = node.get('brand'); b = b.get('name') if isinstance(b, dict) else b
        text = f"{b or ''} {node.get('name') or ''}"
        if not brand_ok(part['brand'], text): return None, f'brand mismatch ({b!r})'
        if PACK.search(node.get('name') or '') and not PACK.search(part['name']): return None, 'multi-pack / bundle'
        # pick the offer that belongs to the matching SKU when the page lists several variants
        pick = None
        for o in offs:
            if isinstance(o, dict) and (not o.get('sku') or id_match(o.get('sku'), mpn, sku_prefix)): pick = o; break
        if pick is None: pick, why = offer_of(node)
        else: why = None
        if not pick: return None, why or 'no offer'
        if pick.get('@type') == 'AggregateOffer' and pick.get('lowPrice') != pick.get('highPrice'): return None, 'multiple variants on the page'
        price = num(pick.get('price') if pick.get('price') is not None else pick.get('lowPrice'))
        if not price or price <= 0: return None, 'no price'
        if not (0.35 * part['price'] <= price <= 2.5 * part['price']): return None, f'price {price} is far from the {part["price"]} list price, treated as a different product'
        return {'price': price, 'regular': None, 'in_stock': offer_stock(pick.get('availability'))}, None
    return None, 'MPN not found on the page'


# ------------------------------------------------------------------ search results
def result_links(h, retailer, limit=6):
    base = f"https://{retailer['host']}/"
    seen, out = set(), []
    for m in re.finditer(retailer['link_re'], h):
        u = urljoin(base, html.unescape(m.group(1)))
        if urlparse(u).hostname != retailer['host']: continue
        u = u.split('#')[0]
        if u in seen: continue
        seen.add(u); out.append(u)
        if len(out) >= limit: break
    return out


def rank_links(links, mpn):
    """Most likely single-item page first: slug starts with the MPN, then contains it; packs/bundles last."""
    m = norm(mpn)
    def key(u):
        slug = re.sub(r'[^a-z0-9]', '', urlparse(u).path.lower().rsplit('/', 1)[-1])
        raw = urlparse(u).path.lower()
        return (bool(PACK.search(raw.replace('-', ' '))), not slug.startswith(m.lower()), m.lower() not in slug)
    return sorted(links, key=key)


def link_plausible(url, part, mpn):
    """Cheap pre-filter on the URL slug before spending a request on the page."""
    slug = norm(urlparse(url).path)
    return norm(mpn) in slug or (brand_ok(part['brand'], urlparse(url).path.replace('-', ' ')) and
                                 sum(1 for t in re.findall(r'[a-z0-9]+', part['name'].lower()) if len(t) > 1 and t in urlparse(url).path.lower()) >= 2)
