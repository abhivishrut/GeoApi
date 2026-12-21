import collections, json, math, pathlib, urllib.parse
ROOT=pathlib.Path(__file__).resolve().parent
def read(p):
    return json.loads(p.read_text(encoding='utf8'),parse_constant=lambda s: (_ for _ in ()).throw(ValueError(s)))
for p in ROOT.rglob('*.json'): read(p)
locations=read(ROOT/'locations.json')
categories=read(ROOT/'categories.json')
known={x['id'] for x in categories}
required=set('id name category subcategory latitude longitude city state country continent discovery_type discovery_description visual_interesting_factor local_theory scientific_explanation mystery_status google_maps_url satellite_view_url street_view_url google_earth_url image_urls image_sources verification_sources coordinates_accuracy verification_status last_verified'.split())
ids=set(); points=set()
for x in locations:
    assert required<=x.keys(),x.get('id')
    assert x['id'] not in ids,x['id']; ids.add(x['id'])
    assert x['category'] in known,x['id']
    assert -90<=x['latitude']<=90 and -180<=x['longitude']<=180,x['id']
    point=(x['latitude'],x['longitude'])
    assert point not in points,('duplicate coordinates',x['id']); points.add(point)
    assert x['discovery_type'] in ('Satellite','Street View','Both')
    assert x['mystery_status'] in ('Explained','Partially Explained','Unexplained','Unverified')
    assert x['coordinates_accuracy'] in ('Verified','Approximate','Unverified')
    assert x['verification_status'] in ('Verified','Partially Verified','Unverified')
    assert x['discovery_description'] and x['visual_interesting_factor'] and x['verification_sources']
    urls=[x['google_maps_url'],x['satellite_view_url'],x['street_view_url'],x['google_earth_url'],
          *x['image_urls'],*x['verification_sources']]
    for u in filter(None,urls):
        p=urllib.parse.urlparse(u)
        assert p.scheme=='https' and p.hostname,(x['id'],u)
    assert set(x['image_urls'])=={s['url'] for s in x['image_sources']}
counts=collections.Counter(x['category'] for x in locations)
assert all(counts[c['id']]==c['location_count'] for c in categories)
stats=read(ROOT/'statistics.json')
assert stats['total_locations']==len(locations) and stats['total_categories']==len(categories)
assert stats['total_verified_locations']==sum(x['verification_status']=='Verified' for x in locations)
assert stats['country_distribution']==dict(collections.Counter(x['country'] for x in locations if x['country']))
for p in (ROOT/'data').glob('*.json'):
    assert all(x['id'] in ids for x in read(p)),p
print(f'Validated {len(locations)} records and {len(categories)} categories.')
