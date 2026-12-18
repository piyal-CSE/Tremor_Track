import asyncio,os,time,json,uuid,secrets,logging,re,hashlib
from contextlib import asynccontextmanager
from fastapi import FastAPI,HTTPException,Depends,Header,Query,Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.responses import JSONResponse
from urllib.parse import urlsplit
from pydantic import BaseModel,Field
from .core import FEED,USGS,get_json,events,detail,distance
from .db import connection,execute,init,DB
log=logging.getLogger('tremor')
from .limits import limit,client
from .impact import build_report

def browser_owner(request:Request,authorization:str=Header(default="")):
    if not re.fullmatch(r"Bearer [a-f0-9]{64}",authorization):raise HTTPException(401,"Browser storage is required for private subscriptions")
    limit(("browser",client(request)),60)
    return {"id":"browser:"+hashlib.sha256(authorization[7:].encode()).hexdigest()}


def public_limit(request:Request):limit(('public',client(request)),60)
def poll_once():
    rows=events(get_json(FEED))
    with connection() as c:
        subs=execute(c,"SELECT * FROM subscriptions WHERE user_id LIKE 'browser:%'").fetchall()
        for q in rows:
            execute(c,'INSERT INTO events(id,event_time,lat,lon,payload) VALUES(?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET event_time=excluded.event_time,lat=excluded.lat,lon=excluded.lon,payload=excluded.payload',(q['id'],q['time'],q['lat'],q['lon'],json.dumps(q)))
            for s in subs:
                if q['time']>s['created'] and q['mag']>=s['min_mag'] and distance(s['lat'],s['lon'],q['lat'],q['lon'])<=s['radius_km']:
                    execute(c,'INSERT INTO alerts(subscription_id,event_id,event_time,payload) VALUES(?,?,?,?) ON CONFLICT(subscription_id,event_id) DO NOTHING',(s['id'],q['id'],q['time'],json.dumps(q)))
async def poll():
    while True:
        try:await asyncio.to_thread(poll_once)
        except Exception:log.exception('USGS polling failed')
        await asyncio.sleep(60)
@asynccontextmanager
async def lifespan(app):
    await asyncio.to_thread(init);task=asyncio.create_task(poll()) if os.getenv('POLL_ENABLED','1')=='1' else None
    try:yield
    finally:
        if task:task.cancel();await asyncio.gather(task,return_exceptions=True)
app=FastAPI(title='Tremor Track',version='3.10.0',lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=os.getenv('CORS_ORIGINS','http://localhost:5173,http://127.0.0.1:5173').split(','),allow_methods=['GET','POST','DELETE'],allow_headers=['Authorization','Content-Type'])
# Restrict resource consumption even when callers rotate browser credentials.
@app.middleware('http')
async def protective_headers(request,call_next):
    if request.method in ('POST','PUT','PATCH'):
        length=request.headers.get('content-length')
        if length is not None and (not length.isdigit() or int(length)>16384):
            return JSONResponse({'detail':'Request too large'},status_code=413)
        body=bytearray()
        async for chunk in request.stream():
            body.extend(chunk)
            if len(body)>16384:return JSONResponse({'detail':'Request too large'},status_code=413)
        request._body=bytes(body)
    response=await call_next(request)
    response.headers['X-Content-Type-Options']='nosniff'
    response.headers['X-Frame-Options']='DENY'
    response.headers['Referrer-Policy']='strict-origin-when-cross-origin'
    response.headers['Permissions-Policy']='camera=(), microphone=(), geolocation=()'
    if request.url.path.startswith('/api/') or request.url.path.startswith('/subscriptions/') or request.url.path in ('/alerts','/subscriptions','/events','/impact'):
        response.headers['Cache-Control']='no-store'
    return response

def safe_usgs_url(value):
    if not isinstance(value,str) or any(ord(c)<32 for c in value) or '\\' in value:return None
    try:
        u=urlsplit(value)
        return value if u.scheme=='https' and u.hostname=='earthquake.usgs.gov' and not u.username and not u.password and u.port in (None,443) else None
    except ValueError:return None

class Subscription(BaseModel):
    lat:float=Field(ge=-90,le=90);lon:float=Field(ge=-180,le=180);radius_km:float=Field(gt=0,le=20000);min_mag:float=Field(ge=-2,le=10)
class Event(BaseModel):event_id:str=Field(pattern=r'^[A-Za-z0-9_-]{1,80}$')
@app.get('/health')
def health():return {'status':'ok','storage':'PostGIS' if DB else 'SQLite'}
@app.post('/subscriptions')
def subscribe(s:Subscription,request:Request,user=Depends(browser_owner)):
    limit(("subscription-create",client(request)),20,3600)
    sid=str(uuid.uuid4())
    with connection() as c:
        if DB:execute(c,'SELECT pg_advisory_xact_lock(hashtext(?))',(user['id'],))
        else:c.execute('BEGIN IMMEDIATE')
        if execute(c,'SELECT COUNT(*) AS n FROM subscriptions WHERE user_id=?',(user['id'],)).fetchone()['n']>=50:raise HTTPException(429,'Subscription limit reached')
        execute(c,'INSERT INTO subscriptions(id,lat,lon,radius_km,min_mag,created,user_id) VALUES(?,?,?,?,?,?,?)',(sid,s.lat,s.lon,s.radius_km,s.min_mag,int(time.time()*1000),user['id']))
    return {'id':sid,'subscription':s.model_dump()}
@app.get('/subscriptions')
def subscriptions(user=Depends(browser_owner)):
    with connection() as c:return [dict(r) for r in execute(c,'SELECT id,lat,lon,radius_km,min_mag,created FROM subscriptions WHERE user_id=?',(user['id'],)).fetchall()]
@app.delete('/subscriptions/{sid}')
def delete_subscription(sid:str,user=Depends(browser_owner)):
    with connection() as c:
        if not execute(c,'SELECT id FROM subscriptions WHERE id=? AND user_id=?',(sid,user['id'])).fetchone():raise HTTPException(404,'Subscription not found')
        execute(c,'DELETE FROM alerts WHERE subscription_id=?',(sid,));execute(c,'DELETE FROM subscriptions WHERE id=? AND user_id=?',(sid,user['id']))
    return {'deleted':sid}
@app.get('/alerts')
def alerts(user=Depends(browser_owner)):
    with connection() as c:return [dict(subscription_id=r['subscription_id'],event=json.loads(r['payload'])) for r in execute(c,'SELECT a.* FROM alerts a JOIN subscriptions s ON s.id=a.subscription_id WHERE s.user_id=? ORDER BY a.event_time DESC LIMIT 200',(user['id'],)).fetchall()]
@app.get('/events',dependencies=[Depends(public_limit)])
def stored_events(lat:float=Query(ge=-90,le=90),lon:float=Query(ge=-180,le=180),radius_km:float=Query(gt=0,le=20000)):
    with connection() as c:
        if DB:rows=execute(c,'SELECT payload FROM events WHERE ST_DWithin(ST_SetSRID(ST_MakePoint(lon,lat),4326)::geography, ST_SetSRID(ST_MakePoint(?,?),4326)::geography, ?) ORDER BY event_time DESC LIMIT 1000',(lon,lat,radius_km*1000)).fetchall()
        else:rows=execute(c,'SELECT payload FROM events ORDER BY event_time DESC LIMIT 20000').fetchall()
    output=[json.loads(r['payload']) for r in rows];return [q for q in output if distance(lat,lon,q['lat'],q['lon'])<=radius_km][:1000]
@app.post('/impact',dependencies=[Depends(public_limit)])
def impact(e:Event):
    try:return build_report(e.event_id,detail(e.event_id),safe_usgs_url)
    except Exception:raise HTTPException(502,'USGS event detail unavailable')
# Same-origin deployment: expose API under /api and optionally serve compiled UI.
from fastapi.routing import APIRoute
from fastapi.staticfiles import StaticFiles
from pathlib import Path
for route in list(app.routes):
    if isinstance(route,APIRoute):
        app.add_api_route('/api'+route.path,route.endpoint,methods=list(route.methods),dependencies=route.dependencies,include_in_schema=False)
if os.getenv('SERVE_FRONTEND','0')=='1':
    dist=Path(__file__).resolve().parent.parent/'dist'
    if dist.is_dir():app.mount('/',StaticFiles(directory=dist,html=True),name='frontend')
