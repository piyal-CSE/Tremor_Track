"""Verified USGS access, spatial distances."""
import math
import httpx
USGS='https://earthquake.usgs.gov/fdsnws/event/1/query'
FEED='https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_hour.geojson'
def distance(lat,lon,lat2,lon2):
    a,b=map(math.radians,(lat,lat2)); d=math.radians(lon2-lon)
    h=math.sin((b-a)/2)**2+math.cos(a)*math.cos(b)*math.sin(d/2)**2
    return 6371*2*math.asin(math.sqrt(max(0,min(1,h))))
def get_json(url,params=None):
    with httpx.Client(timeout=25,follow_redirects=False) as c:
        r=c.get(url,params=params);r.raise_for_status();return r.json()
def events(payload):
    output=[]
    for f in payload['features']:
        p=f['properties'];lon,lat,depth=f['geometry']['coordinates']
        if p.get('type')!='earthquake' or p.get('mag') is None:continue
        if not all(math.isfinite(v) for v in (lon,lat,depth,p['mag'],p['time'])) or not(-180<=lon<=180 and -90<=lat<=90):continue
        output.append(dict(id=f['id'],lat=lat,lon=lon,depth=depth,mag=p['mag'],time=p['time'],place=p.get('place'),url=p.get('url')))
    return output
def detail(event_id):
    return get_json(USGS,{'format':'geojson','eventid':event_id})
