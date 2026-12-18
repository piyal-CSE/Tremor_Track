import pytest
from backend.core import distance,events
from research.forecast_model import forecast_counts,omori_integral
from research.evaluate import evaluate

def test_distance():assert distance(0,179,0,-179)==pytest.approx(222.39,abs=.02)
def test_omori():assert omori_integral(0,2)==pytest.approx(omori_integral(0,1)+omori_integral(1,2))
def test_forecast():
    f=forecast_counts(5,2);assert 0<f['probability_at_least_one']<1;assert f['expected_count']>0;assert f['predictive_interval_90'][0]<=f['predictive_interval_90'][1]
def test_empty():assert events({'features':[]})==[]
def test_evaluation():
    # Synthetic fixtures only, never presented as observed data.
    result=evaluate([i%5 for i in range(100)]);assert result['test_days']>0;assert all(v['mae']>=0 for v in result['metrics'].values())
def test_api(tmp_path,monkeypatch):
    from fastapi.testclient import TestClient
    from backend.main import app
    monkeypatch.setenv('SQLITE_PATH',str(tmp_path/'db.sqlite'));monkeypatch.setenv('POLL_ENABLED','0')
    a={'Authorization':'Bearer '+'a'*64};b={'Authorization':'Bearer '+'b'*64}
    with TestClient(app) as c:
        assert c.get('/api/health').status_code==200
        assert c.get('/alerts').status_code==401
        assert c.post('/auth/login',json={}).status_code==404
        assert c.get('/events',params={'lat':0,'lon':0,'radius_km':100}).status_code==200
        r=c.post('/subscriptions',headers=a,json={'lat':0,'lon':0,'radius_km':100,'min_mag':5});assert r.status_code==200
        sid=r.json()['id'];assert len(c.get('/subscriptions',headers=a).json())==1
        assert c.get('/subscriptions',headers=b).json()==[]
        assert c.delete('/subscriptions/'+sid,headers=b).status_code==404
        assert c.post('/ask',headers=a,json={'question':'test'}).status_code==404
        assert c.post('/api/ask',headers=a,json={'question':'test'}).status_code==404
        assert 'ai_configured' not in c.get('/health').json()
        assert c.delete('/subscriptions/'+sid,headers=a).status_code==200
def test_poll_dedup(tmp_path,monkeypatch):
    import json,time
    from backend import main
    from backend.db import init,connection,execute
    monkeypatch.setenv('SQLITE_PATH',str(tmp_path/'poll.sqlite'));init();now=int(time.time()*1000)
    with connection() as c:execute(c,'INSERT INTO subscriptions(id,lat,lon,radius_km,min_mag,created,user_id) VALUES(?,?,?,?,?,?,?)',('s',0,0,500,4,now-1000,'browser:fixture'))
    feature={'id':'event','properties':{'type':'earthquake','mag':5,'time':now,'place':'fixture'},'geometry':{'coordinates':[0,0,10]}}
    monkeypatch.setattr(main,'get_json',lambda *a,**k:{'features':[feature]});main.poll_once();main.poll_once()
    with connection() as c:assert len(execute(c,'SELECT * FROM alerts').fetchall())==1;assert len(execute(c,'SELECT * FROM events').fetchall())==1

def test_public_and_legacy(tmp_path,monkeypatch):
    import sqlite3,time,json
    from fastapi.testclient import TestClient
    from backend import main
    from backend.db import connection,execute
    path=str(tmp_path/'legacy.sqlite');monkeypatch.setenv('SQLITE_PATH',path);monkeypatch.setenv('POLL_ENABLED','0')
    with sqlite3.connect(path) as c:
        c.execute('CREATE TABLE subscriptions (id TEXT PRIMARY KEY, lat DOUBLE PRECISION NOT NULL, lon DOUBLE PRECISION NOT NULL, radius_km DOUBLE PRECISION NOT NULL, min_mag DOUBLE PRECISION NOT NULL, created BIGINT NOT NULL)')
        c.execute('INSERT INTO subscriptions VALUES(?,?,?,?,?,?)',('legacy',0,0,100,4,0))
    now=int(time.time()*1000)
    monkeypatch.setattr(main,'detail',lambda _: {'properties':{'time':now-86400000,'mag':6,'products':{}},'geometry':{'coordinates':[0,0,10]}})
    monkeypatch.setattr(main,'get_json',lambda *a,**k:{'features':[]})
    with TestClient(main.app) as c:
        assert c.post('/api/impact',json={'event_id':'fixture'}).status_code==200
        assert c.post('/api/forecast',json={'event_id':'fixture'}).status_code==404
        a={'Authorization':'Bearer '+'a'*64};b={'Authorization':'Bearer '+'b'*64}
        assert c.get('/subscriptions',headers=a).json()==[]
        sid=c.post('/subscriptions',headers=a,json={'lat':0,'lon':0,'radius_km':100,'min_mag':5}).json()['id']
        with connection() as conn:
            execute(conn,'INSERT INTO alerts VALUES(?,?,?,?)',(sid,'fixture',now,json.dumps({'id':'fixture'})))
            execute(conn,'INSERT INTO alerts VALUES(?,?,?,?)',('legacy','old',now,json.dumps({'id':'old'})))
        assert len(c.get('/alerts',headers=a).json())==1
        assert c.get('/alerts',headers=b).json()==[]

def test_shared_rate_limit(tmp_path,monkeypatch):
    from backend.db import init
    from backend.limits import limit
    from fastapi import HTTPException
    from concurrent.futures import ThreadPoolExecutor
    monkeypatch.setenv('SQLITE_PATH',str(tmp_path/'quota.sqlite'));init()
    def hit(_):
        try:limit(('test','shared'),5);return True
        except HTTPException as e:assert e.status_code==429;return False
    with ThreadPoolExecutor(max_workers=8) as pool:assert sum(pool.map(hit,range(20)))==5

def test_production_guards(tmp_path,monkeypatch):
    from fastapi.testclient import TestClient
    from backend import main
    monkeypatch.setenv('SQLITE_PATH',str(tmp_path/'guards.sqlite'));monkeypatch.setenv('POLL_ENABLED','0')
    monkeypatch.setattr(main,'detail',lambda _: {'properties':{'url':'https://evil.example/','products':{}}})
    with TestClient(main.app) as c:
        r=c.get('/api/health');assert r.headers['x-frame-options']=='DENY';assert r.headers['cache-control']=='no-store'
        assert c.post('/api/impact',content=b'x'*17000).status_code==413
        r=c.post('/api/impact',json={'event_id':'fixture'});assert r.status_code==200;assert r.json()['official_event'] is None
        assert c.post('/forecast',json={'event_id':'fixture'}).status_code==404
        assert c.post('/api/forecast',json={'event_id':'fixture'}).status_code==404
