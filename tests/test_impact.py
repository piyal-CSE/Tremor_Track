from backend.impact import build_report
from backend.main import safe_usgs_url

BASE = 'https://earthquake.usgs.gov/product/'
def make_product(weight, updated, name, **kwargs):
    return dict(preferredWeight=weight, updateTime=updated, source='us',
                contents={name:{'url':BASE+name}}, **kwargs)

def test_preferred_official_product_and_root_pager_files():
    report = build_report('fixture', {'properties':{'mmi':6.2,'cdi':None,'felt':0,'tsunami':0,'products':{
        'shakemap':[make_product(1,300,'download/intensity.jpg'),make_product(5,200,'download/intensity.jpg'),make_product(8,400,'download/intensity.jpg',status='DELETE')],
        'losspager':[dict(make_product(3,100,'onepager.pdf'),properties={'alertlevel':'Yellow','maxmmi':'6.3'},contents={
            'onepager.pdf':{'url':BASE+'onepager.pdf'},'alertecon.png':{'url':BASE+'alertecon.png'},
            'exposure.png':{'url':BASE+'exposure.png'},'alertfatal.png':{'url':'https://evil.example/asset.png'},
            'other.html':{'url':BASE+'other.html'},'json/exposures.json':{'url':BASE+'json/exposures.json'}})]
    }}},safe_usgs_url)
    assert report['products']['shakemap'][0]['updateTime']==200
    assert len(report['products']['shakemap'])==2
    assert report['pager_alert']=='yellow'
    assert report['felt_reports']==0 and report['tsunami_flag']==0
    assert report['reported_cdi'] is None
    links=report['products']['losspager'][0]['links']
    assert 'onepager.pdf' in links and 'alertecon.png' in links and 'json/exposures.json' in links
    assert 'alertfatal.png' not in links and 'other.html' not in links

def test_missing_and_invalid_fields_not_zero():
    r=build_report('fixture',{'properties':{'mmi':float('nan'),'cdi':99,'alert':'unknown','tsunami':'0','url':'http://earthquake.usgs.gov/','products':{'shakemap':None,'losspager':[None]}}},safe_usgs_url)
    assert all(r[k] is None for k in ('reported_mmi','reported_cdi','pager_alert','tsunami_flag','felt_reports','official_event'))
    assert r['products']=={'shakemap':[],'losspager':[]}

def test_impact_api_public_and_upstream_failure(tmp_path,monkeypatch):
    from backend import main
    from fastapi.testclient import TestClient
    monkeypatch.setenv('SQLITE_PATH',str(tmp_path/'impact.sqlite'))
    monkeypatch.setenv('POLL_ENABLED','0')
    monkeypatch.setattr(main,'detail',lambda _: {'properties':{'products':{'losspager':[make_product(1,1,'onepager.pdf')]}}})
    with TestClient(main.app) as c:
        r=c.post('/api/impact',json={'event_id':'fixture'})
        assert r.status_code==200 and r.json()['products']['losspager'][0]['links']['onepager.pdf']==BASE+'onepager.pdf'
        assert r.headers['cache-control']=='no-store'
        assert c.post('/api/impact',json={'event_id':'https://example.org'}).status_code==422
        def fail(_):raise RuntimeError('upstream unavailable')
        monkeypatch.setattr(main,'detail',fail)
        assert c.post('/api/impact',json={'event_id':'fixture'}).status_code==502
