"""Read-only local JSON API. Run: python server.py --port 8080"""
import argparse, json, math, random
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs, unquote

ROOT=Path(__file__).resolve().parent
def read(name):
    return json.loads((ROOT/name).read_text(encoding='utf-8'))
LOCATIONS=read('locations.json')
BY_ID={x['id']:x for x in LOCATIONS}
def distance(lat,lon,a,b):
    p,q=math.radians(lat),math.radians(a)
    d=q-p
    e=math.radians(b-lon)
    h=math.sin(d/2)**2+math.cos(p)*math.cos(q)*math.sin(e/2)**2
    return 6371.0088*2*math.asin(math.sqrt(min(1,max(0,h))))

def query_locations(params):
    get=lambda k,default='':params.get(k,[default])[0]
    limit=int(get('limit','50')); offset=int(get('offset','0'))
    if not 1<=limit<=200 or offset<0: raise ValueError('limit must be 1–200 and offset nonnegative')
    result=LOCATIONS
    term=get('q').casefold()
    if term:
        result=[x for x in result if term in x['name'].casefold()]
    category=get('category')
    if category: result=[x for x in result if category==x['category']]
    for key in ('country','state','city','mystery_status','verification_status','discovery_type'):
        value=get(key).casefold()
        if value:
            result=[x for x in result if value==str(x.get(key) or '').casefold()]
    for key,field in [('has_photos','image_urls')]:
        value=get(key).lower()
        if value:
            if value not in ('true','false'): raise ValueError(key+' must be true or false')
            expected=value=='true'
            result=[x for x in result if bool(x[field]) is expected]
    if any(get(k) for k in ('lat','lon','radius_km')):
        if not get('lat') or not get('lon'): raise ValueError('lat and lon are both required')
        lat=float(get('lat')); lon=float(get('lon')); radius=float(get('radius_km','50'))
        if not (-90<=lat<=90 and -180<=lon<=180 and 0<radius<=20040): raise ValueError('invalid coordinates or radius')
        ranked=sorted(((distance(lat,lon,x['latitude'],x['longitude']),x) for x in result),key=lambda t:t[0])
        result=[dict(x,distance_km=round(d,3)) for d,x in ranked if d<=radius]
    return dict(total=len(result),limit=limit,offset=offset,results=result[offset:offset+limit])

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path=urlparse(self.path); route=unquote(path.path).rstrip('/') or '/'
        status=200
        try:
            if route=='/': data=read('api.json')
            elif route=='/locations': data=query_locations(parse_qs(path.query))
            elif route=='/locations/random': data=random.choice(LOCATIONS)
            elif route.startswith('/locations/'):
                data=BY_ID.get(route.split('/')[-1])
                if data is None: status=404; data={'error':'Location not found'}
            elif route in ('/categories','/statistics'):
                data=read(route[1:]+'.json')
            else: status=404; data={'error':'Route not found'}
        except (ValueError,OverflowError) as e:
            status=400; data={'error':str(e)}
        body=json.dumps(data,ensure_ascii=False,allow_nan=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type','application/json; charset=utf-8')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers(); self.wfile.write(body)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--port',type=int,default=8080)
    args=parser.parse_args()
    print(f'GeoAPI listening on http://127.0.0.1:{args.port}',flush=True)
    ThreadingHTTPServer(('127.0.0.1',args.port),Handler).serve_forever()
