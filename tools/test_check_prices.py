#!/usr/bin/env python3
"""Checks for tools/check_prices.py + tools/discover.py with no network: old and new sources/prices formats,
best-offer rule, strict product identity, robots.txt rules, per-host pacing, and a clean stop before the time cap.
Run: python3 tools/test_check_prices.py"""
import json, sys, time, tempfile, pathlib, unittest, io, contextlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import check_prices as C, discover as D

PART = {'brand': 'Magpul', 'name': 'PMAG 30 AR/M4 GEN M3', 'price': 15.95}


def page(sku, price=15.15, avail='InStock', name='Magpul PMAG M3 30 Round - Black', brand='Magpul Industries', extra=''):
    ld = {'@type': 'Product', 'name': name, 'sku': sku, 'brand': {'@type': 'Brand', 'name': brand},
          'offers': {'@type': 'Offer', 'price': str(price), 'availability': 'https://schema.org/' + avail}}
    return f'<html><script type="application/ld+json">{json.dumps(ld)}</script>{extra}' + 'x' * 1600 + '</html>'


class Formats(unittest.TestCase):
    def test_old_source_format(self):
        l = C.source_links({'url': 'https://a.test/x', 'opts': {'k': 'v'}})
        self.assertEqual(len(l), 1); self.assertTrue(l[0]['baseline']); self.assertEqual(l[0]['opts'], {'k': 'v'})
    def test_new_source_format(self):
        l = C.source_links({'url': 'https://a.test/x', 'links': [{'retailer': 'A', 'url': 'https://a.test/x'}, {'retailer': 'B', 'url': 'https://b.test/y'}, {'url': 'https://b.test/y'}]})
        self.assertEqual([x['retailer'] for x in l], ['A', 'B']); self.assertTrue(l[0]['baseline'] and not l[1]['baseline'])
    def test_baseline_url_always_first(self):
        l = C.source_links({'url': 'https://a.test/x', 'links': [{'retailer': 'B', 'url': 'https://b.test/y'}]})
        self.assertEqual(l[0]['url'], 'https://a.test/x')

    def offer(self, url, price, stock=True, status='ok', base=False):
        return {'retailer': url, 'url': url, 'price': price, 'regular': None, 'inStock': stock, 'checkedAt': 'x', 'status': status, 'note': None, **({'baseline': True} if base else {})}
    def test_best_prefers_in_stock_then_lowest(self):
        a, b, c = self.offer('a', 20, True, base=True), self.offer('b', 15, False), self.offer('c', 18, None)
        self.assertEqual(C.pick_best([a, b, c])['url'], 'c')          # b is cheaper but out of stock; unknown stock counts as available
        self.assertEqual(C.pick_best([self.offer('a', 20, False), self.offer('b', 15, False)])['url'], 'b')   # nothing in stock: lowest
        self.assertIsNone(C.pick_best([self.offer('a', None, None, 'blocked')]))
    def test_entry_keeps_old_top_level_fields(self):
        e = C.part_entry([self.offer('a', 20, True, base=True), self.offer('b', 15, True)])
        for k in ('url', 'checkedAt', 'price', 'regular', 'inStock', 'status', 'note'): self.assertIn(k, e)
        self.assertEqual((e['price'], e['url'], e['status']), (15, 'b', 'ok')); self.assertEqual(len(e['offers']), 2)
        self.assertEqual(e['offers'][0]['url'], 'b')                  # best first
    def test_single_offer_has_no_offers_array(self):
        e = C.part_entry([self.offer('a', 20, True, base=True)]); self.assertNotIn('offers', e)
    def test_nothing_ok_uses_baseline_state(self):
        e = C.part_entry([self.offer('a', None, None, 'blocked', True), self.offer('b', None, None, 'unavailable')])
        self.assertEqual((e['status'], e['url']), ('blocked', 'a'))


class Identity(unittest.TestCase):
    def ident(self, h, mpn='MAG557', prefix=''): return D.identify(h, PART, mpn, prefix, C.num, C.offer_stock)
    def test_exact_and_black_variant(self):
        self.assertEqual(self.ident(page('MAG557'))[0]['price'], 15.15)
        self.assertEqual(self.ident(page('MAG557-BLK'))[0]['price'], 15.15)
    def test_other_color_rejected(self): self.assertIsNone(self.ident(page('MAG557-MCT'))[0])
    def test_other_product_rejected(self): self.assertIsNone(self.ident(page('MAG560'))[0])
    def test_wrong_brand_rejected(self): self.assertIn('brand', self.ident(page('MAG557', brand='Other Co', name='Mag 30'))[1])
    def test_multi_pack_rejected(self): self.assertIn('pack', self.ident(page('MAG557', name='3-Pack Magpul PMAG 30'))[1])
    def test_price_sanity(self): self.assertIn('far from', self.ident(page('MAG557', price=900))[1])
    def test_sku_prefix(self): self.assertIsNotNone(self.ident(page('TSMAG557-BLK'), prefix='TS')[0])
    def test_stock_read(self): self.assertFalse(self.ident(page('MAG557', avail='OutOfStock'))[0]['in_stock'])
    def test_no_mpn_no_match(self): self.assertIsNone(self.ident(page('MAG557'), mpn=None)[0])
    def test_harvest(self): self.assertEqual(D.harvest_mpn(page('MAG557-BLK')), 'MAG557-BLK')


class Robots(unittest.TestCase):
    def test_rules(self):
        r = D.parse_robots('User-agent: Googlebot\nDisallow: /\n\nUser-agent: *\nDisallow: /search\nDisallow: /*?q=*\nAllow: /search/ok\n')
        self.assertFalse(D.robots_allows(r, '/search?q=x')); self.assertFalse(D.robots_allows(r, '/shop?q=x'))
        self.assertTrue(D.robots_allows(r, '/products/a')); self.assertTrue(D.robots_allows(r, '/search/ok'))
    def test_empty_means_allowed(self): self.assertTrue(D.robots_allows([], '/search?q=x'))


class Pacing(unittest.TestCase):
    def test_same_host_spaced_other_hosts_overlap(self):
        p = C.Pacer(0.2, 0.0); hits = []
        tasks = [('a', lambda: hits.append(('a', time.time()))), ('a', lambda: hits.append(('a', time.time()))), ('b', lambda: hits.append(('b', time.time())))]
        t0 = time.time(); C.run_tasks(tasks, p, t0 + 5)
        a = [t for h, t in hits if h == 'a']
        self.assertGreaterEqual(a[1] - a[0], 0.19)                     # never faster than the per-host gap
        self.assertEqual(hits[1][0], 'b')                              # b ran while a was waiting
    def test_deadline_leaves_tasks_pending(self):
        left = C.run_tasks([('a', lambda: None)] * 3, C.Pacer(0.0, 0.0), time.time() - 1)
        self.assertEqual(len(left), 3)


class EndToEnd(unittest.TestCase):
    """main() against a temp data dir and a fake network."""
    def setUp(self):
        self.d = pathlib.Path(tempfile.mkdtemp()); (self.d / 'data').mkdir(); (self.d / 'src').mkdir()
        (self.d / 'src/template.html').write_text("{id:'p1', brand:'Magpul', name:'PMAG 30', price:15.95, x:1},{id:'p2', brand:'Magpul', name:'Other', price:20.00, x:1}")
        self.write('sources.json', {'parts': {'p1': {'url': 'https://base.test/p1'}, 'p2': {'url': 'https://base.test/p2'}}})
        self.write('retailers.json', {'retailers': [{'id': 's', 'name': 'Shop', 'host': 'shop.test', 'enabled': True, 'search': 'https://shop.test/?s={q}',
                                                     'link_re': 'href="(/products/[^"]+)"'}]})
        self.old_root, self.old_fetch, self.old_rules = C.ROOT, C.fetch, C.robots_rules
        C.ROOT = self.d; C.robots_rules = lambda host, cache: []
    def tearDown(self): C.ROOT, C.fetch, C.robots_rules = self.old_root, self.old_fetch, self.old_rules
    def write(self, name, obj): (self.d / 'data' / name).write_text(json.dumps(obj))
    def read(self, name): return json.loads((self.d / 'data' / name).read_text())
    def run_main(self, *args):
        sys.argv = ['check_prices.py', '--delay', '0', *args]
        with contextlib.redirect_stdout(io.StringIO()) as out: C.main()
        return out.getvalue()
    def net(self, url, calls):
        calls.append(url)
        if url.startswith('https://base.test/p1'): return page('MAG557', 15.95)
        if url.startswith('https://base.test/p2'): return page('OTHER1', 20.0)
        if url.startswith('https://shop.test/?s='): return '<a href="/products/mag557-pmag-30">x</a><a href="/products/6-pack-mag557">y</a>' + 'x' * 1600
        if url.startswith('https://shop.test/products/mag557-pmag-30'): return page('MAG557-BLK', 14.5)
        raise C.Unavailable('HTTP 404')

    def test_old_format_data_is_read_and_discovery_adds_offer(self):
        self.write('prices.json', {'generatedAt': 'x', 'parts': {'p1': {'url': 'https://base.test/p1', 'checkedAt': '2026-01-01T00:00:00Z', 'price': 16.0, 'regular': None, 'inStock': True, 'status': 'ok', 'note': None}}})
        calls = []; C.fetch = lambda u: self.net(u, calls)
        self.run_main('--discover', '5')
        p = self.read('prices.json')['parts']['p1']
        self.assertEqual((p['price'], p['url']), (14.5, 'https://shop.test/products/mag557-pmag-30'))   # best offer in the old fields
        self.assertEqual([o['retailer'] for o in p['offers']][0], 'Shop'); self.assertEqual(len(p['offers']), 2)
        self.assertNotIn('offers', self.read('prices.json')['parts']['p2'])
        self.assertEqual(self.read('history.json')['parts']['p1']['days'][-1][1], 14.5)
        self.assertEqual(self.read('offers-candidates.json')['parts']['p1']['mpn'], 'MAG557')
        self.assertFalse(any('6-pack' in c for c in calls))       # the multi-pack page is never even fetched
        # second run: re-checks the cached candidate, does not search again
        calls.clear(); self.run_main('--discover', '5')
        self.assertFalse(any('?s=' in c for c in calls)); self.assertTrue(any('products/mag557-pmag-30' in c for c in calls))
    def test_stop_before_cap_keeps_previous_offers(self):
        prev = {'url': 'https://base.test/p1', 'checkedAt': '2026-01-01T00:00:00Z', 'price': 16.0, 'regular': None, 'inStock': True, 'status': 'ok', 'note': None}
        self.write('prices.json', {'parts': {'p1': prev, 'p2': dict(prev, url='https://base.test/p2', price=21.0)}})
        calls = []; C.fetch = lambda u: self.net(u, calls)
        out = self.run_main('--max-minutes', '0')
        self.assertIn('STOPPED EARLY', out); self.assertEqual(calls, [])
        parts = self.read('prices.json')['parts']
        self.assertEqual((parts['p1']['price'], parts['p2']['price']), (16.0, 21.0))
        self.assertEqual(self.read('history.json')['parts'], {})   # nothing fresh, nothing added to history
    def test_blocked_baseline_with_ok_second_store(self):
        self.write('sources.json', {'parts': {'p1': {'url': 'https://base.test/p1', 'links': [{'retailer': 'Base', 'url': 'https://base.test/p1'}, {'retailer': 'Shop', 'url': 'https://shop.test/products/mag557-pmag-30'}]}}})
        def net(u):
            if u.startswith('https://base.test'): raise C.Blocked('HTTP 403')
            return page('MAG557-BLK', 14.5)
        C.fetch = net; self.run_main('--no-discover')
        p = self.read('prices.json')['parts']['p1']
        self.assertEqual((p['status'], p['price']), ('ok', 14.5))
        self.assertEqual([o['status'] for o in p['offers']], ['ok', 'blocked'])


if __name__ == '__main__':
    unittest.main(verbosity=1)
