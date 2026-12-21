"""Build the discovery catalog from the reviewed editorial rows."""
import collections, datetime, json, pathlib, urllib.parse
ROOT=pathlib.Path(__file__).resolve().parent
TODAY=datetime.date.today().isoformat()
REVIEW_DATE='2026-12-21'
def save(name,data):
    p=ROOT/name
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf8')

NASA='https://assets.science.nasa.gov/dynamicimage/assets/science/'
PHOTOS={
 'richat':[(NASA+'psd/photojournal/pia/pia04/pia04962/PIA04962.jpg',
             'https://science.nasa.gov/photojournal/richat-structure-mauritania-anaglyph-landsat-image-over-srtm-elevation/','NASA/JPL/NIMA')],
 'marree':[(NASA+'esd/eo/images/imagerecords/146000/146061/marreeman_oli_2019173.jpg?w=720&h=700&fit=clip',
             'https://science.nasa.gov/earth/earth-observatory/marree-man-146061/','NASA Earth Observatory / USGS Landsat')],
 'blue_hole':[(NASA+'esd/eo/images/imagerecords/37000/37741/greatbluehole_ali_2009083.jpg?w=720&h=480&fit=clip',
             'https://science.nasa.gov/earth/earth-observatory/great-blue-hole-belize-37741/','NASA Earth Observatory / EO-1 ALI')]
}
locations=[]
for line in (ROOT/'discoveries.txt').read_text(encoding='utf8').splitlines():
    if not line.strip(): continue
    ident,name,country,continent,city,state,lat,lon,category,desc,factor,explanation,ref=line.split('|')
    lat,lon=float(lat),float(lon)
    street=ident=='pigeons'
    coords=f'{lat},{lon}'
    maps='https://www.google.com/maps/search/?'+urllib.parse.urlencode({'api':1,'query':coords})
    satellite=None if street else 'https://www.google.com/maps/@?'+urllib.parse.urlencode(
        {'api':1,'map_action':'map','center':coords,'zoom':16,'basemap':'satellite'})
    streeturl=('https://www.google.com/maps/@?'+urllib.parse.urlencode(
        {'api':1,'map_action':'pano','viewpoint':coords})) if street else None
    refs=[ref]
    if street:
        refs+=['https://as.com/diarioas/2020/10/24/actualidad/1603554765_790121.html',
               'https://timesofindia.indiatimes.com/etimes/trending/who-are-the-pigeon-people-of-japan-caught-on-google-maps-camera/articleshow/120641436.cms']
    photos=PHOTOS.get(ident,[])
    locations.append(dict(id=ident,name=name,category=category,subcategory=category,
      latitude=lat,longitude=lon,city=None if ident=='blood_falls' else city,state=state or None,
      country=None if country=='Antarctica' else country,continent=continent,
      discovery_type='Street View' if street else 'Satellite',
      discovery_description=desc,visual_interesting_factor=factor,local_theory=None,
      scientific_explanation=explanation,
      mystery_status='Partially Explained' if ident in ('marree','hummingbird','monkey','atacama','longman','cerne','darvaza') else 'Explained',
      google_maps_url=maps,satellite_view_url=satellite,street_view_url=streeturl,
      google_earth_url=f'https://earth.google.com/web/@{lat},{lon},0a,1500d,35y,0h,0t,0r' if not street else None,
      image_urls=[p[0] for p in photos],
      image_sources=[dict(url=u,source_page=p,credit=c,rights='NASA usage guidelines; check third-party credits',
                          access_checked=REVIEW_DATE) for u,p,c in photos],
      verification_sources=refs,coordinates_accuracy='Approximate',
      verification_status='Partially Verified',last_verified=REVIEW_DATE,
      imagery_review=dict(google_satellite='faint_inconclusive' if ident=='desert_breath' else 'not_checked',
          street_view='viewpoint_opened_no_visible_panorama' if street else 'not_checked',
          checked_on=REVIEW_DATE if ident=='desert_breath' or street else None,
          note=('Google Maps showed a faint pattern; full spiral could not be confirmed.' if ident=='desert_breath'
                else 'The viewpoint opened without a visible panorama. Historical scene availability is unconfirmed.' if street else 'Feature documented by source; current Google imagery not inspected.'))))
locations.sort(key=lambda x:x['id'])
counts=collections.Counter(x['category'] for x in locations)
categories=[dict(id=k,name=k.replace('_',' ').title(),location_count=n) for k,n in sorted(counts.items())]
countries=collections.Counter(x['country'] for x in locations if x['country'])
types=collections.Counter(x['discovery_type'] for x in locations)
stats=dict(total_locations=len(locations),total_categories=len(categories),
  total_verified_locations=sum(x['verification_status']=='Verified' for x in locations),
  country_distribution=dict(sorted(countries.items())),locations_without_country=sum(x['country'] is None for x in locations),
  satellite_only_discoveries=types['Satellite'],street_view_discoveries=types['Street View'],
  both_discoveries=types['Both'],locations_with_photographs=sum(bool(x['image_urls']) for x in locations),
  locations_requiring_further_verification=sum(x['verification_status']!='Verified' for x in locations),
  limitations=['Discovery types describe documented viewing modes, not current Google coverage.',
   'All coordinate pins are approximate. Google imagery and panoramas require further review.',
   'The 500-location and 100-category targets remain unmet.'])
save('locations.json',locations)
save('categories.json',categories)
save('statistics.json',stats)
groups={k:[] for k in ('satellite_discoveries','streetview_discoveries','mysterious_locations',
 'funny_discoveries','military_discoveries','strange_land_patterns','unusual_natural_formations','unexplained_discoveries')}
natural={'concentric_ridges','face_like_terrain','heart_shaped_islands','marine_sinkholes',
         'pink_lakes','red_ice_staining','geothermal_mounds','mineral_pools','stone_trails'}
for x in locations:
    if x['discovery_type']=='Satellite': groups['satellite_discoveries'].append(x)
    else: groups['streetview_discoveries'].append(x); groups['funny_discoveries'].append(x)
    if x['category'] in natural: groups['unusual_natural_formations'].append(x)
    elif x['discovery_type']=='Satellite': groups['strange_land_patterns'].append(x)
    if x['mystery_status']=='Partially Explained':
        groups['mysterious_locations'].append(x)
        groups['unexplained_discoveries'].append(x)
    if x['category']=='star_fortifications': groups['military_discoveries'].append(x)
for k,v in groups.items(): save('data/'+k+'.json',v)
save('api.json',dict(name='GeoAPI – Visual Geographical Discoveries',schema_version='2.0.0',
 generated_at=TODAY,files=['locations.json','categories.json','statistics.json'],
 endpoints=['/locations','/locations/{id}','/locations/random','/categories','/statistics']))
print(json.dumps(stats,ensure_ascii=True))
