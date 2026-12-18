import {useEffect,useRef,useState} from 'react';
import {download} from './advanced';
import type {Quake} from './data';
import {asset,intensityIndex,intensityLevels,officialUrl,parseImpact,utc,type ImpactProduct,type ImpactReport} from './impact';

function External({url,children}:{url:string|null;children:React.ReactNode}){
  return url?<a href={url} target="_blank" rel="noreferrer">{children} ↗</a>:null;
}
function ProductMeta({product}:{product:ImpactProduct|undefined}){
  return product?<p className="muted product-meta">USGS product{product.source?' · '+product.source:''} · Updated {utc(product.updateTime)}</p>:null;
}
function ProductImage({url,title,description,zoomable=false}:{url:string|null;title:string;description:string;zoomable?:boolean}){
  const [failed,setFailed]=useState(false);
  const [zoom,setZoom]=useState(100);
  const viewport=useRef<HTMLDivElement>(null);
  useEffect(()=>{setFailed(false);setZoom(100);},[url]);
  return <article className="panel impact-image">
    <h2>{title}</h2><p className="muted">{description}</p>
    {!url?<div className="impact-empty">No official image available for this event.</div>:failed?<div className="impact-empty" role="status">The image could not be loaded. <External url={url}>Open official image</External></div>:<>
      {zoomable&&<div className="toolbar impact-interactive">
        <button aria-label="Zoom out" disabled={zoom<=100} onClick={()=>setZoom(z=>Math.max(100,z-50))}>−</button>
        <output aria-live="polite">{zoom}%</output>
        <button aria-label="Zoom in" disabled={zoom>=300} onClick={()=>setZoom(z=>Math.min(300,z+50))}>+</button>
        <button onClick={()=>{setZoom(100);viewport.current?.scrollTo(0,0);}}>Fit image</button>
      </div>}
      <div className={'impact-image-viewport'+(zoomable?' zoomable':'')} ref={viewport} tabIndex={zoomable?0:undefined} role={zoomable?'region':undefined} aria-label={zoomable?'ShakeMap image, scroll to pan when zoomed':undefined}>
        <img src={url} alt={title+' — official USGS product'} style={{width:zoomable?zoom+'%':'100%'}} onError={()=>setFailed(true)} referrerPolicy="no-referrer"/>
      </div>
      <p className="muted impact-interactive"><External url={url}>Open original image</External>{zoomable?' · Zoom and scroll to inspect the map.':''}</p>
    </>}
  </article>
}
function Scale({value}:{value:number|null}){
  const idx=intensityIndex(value);
  return <article className="panel">
    <h2>Ground shaking intensity</h2>
    <p>{idx===null?'Maximum reported MMI is unavailable.':<>Reported MMI: <b>{value?.toFixed(1)} · {intensityLevels[idx][0]} ({intensityLevels[idx][1]})</b></>}</p>
    <div className="intensity-scale" aria-label="Modified Mercalli intensity scale, 1 to 12">
      {intensityLevels.map(([roman,label,color],i)=><span key={roman} className={idx===i?'marked':''} style={{backgroundColor:color}} title={label} aria-label={roman+' '+label+(idx===i?' (reported approximate category)':'')}>{roman}</span>)}
    </div>
    <div className="intensity-labels"><span>Not felt</span><span>Extreme</span></div>
    <p className="muted">The marker rounds the reported MMI to the nearest category. Intensity describes shaking at locations, not earthquake magnitude. <a href="https://www.usgs.gov/programs/earthquake-hazards/modified-mercalli-intensity-scale" target="_blank" rel="noreferrer">USGS scale reference ↗</a></p>
  </article>
}
function exportReport(q:Quake,r:ImpactReport){
  const fmt=(v:unknown)=>v==null?'Unavailable':String(v);
  const products=Object.entries(r.products).flatMap(([kind,items])=>items.slice(0,1).flatMap(p=>[kind+' | '+utc(p.updateTime),...Object.entries(p.links).flatMap(([name,url])=>officialUrl(url)?[name+': '+officialUrl(url)]:[])]));
  const body=[
    'TREMOR TRACK | USGS IMPACT ASSESSMENT',q.place,'Event ID: '+q.id,'Origin: '+utc(q.time),'Magnitude: '+fmt(q.mag),'Depth (km): '+q.depth,'Latitude / longitude: '+q.lat+', '+q.lon,
    'Retrieved: '+utc(r.retrieved_at),'Event updated: '+utc(r.event_updated),'Reported MMI: '+fmt(r.reported_mmi),'Reported CDI: '+fmt(r.reported_cdi),'Felt reports: '+fmt(r.felt_reports),'PAGER alert: '+fmt(r.pager_alert),'Tsunami flag: '+fmt(r.tsunami_flag),
    'Official event: '+(officialUrl(r.official_event)||officialUrl(q.url)||'Unavailable'),'','USGS product links:',...products,'',
    'Missing fields mean unavailable, not zero impact. PAGER estimates are modeled, not confirmed losses. The tsunami flag is not an official warning.'
  ].join('\n');
  download('Tremor-Track-impact-'+q.id+'.txt',body,'text/plain;charset=utf-8');
}
export default function ImpactAssessment({selected,onSelectEvent,base}:{selected:Quake|null;onSelectEvent:()=>void;base:string}){
  const [report,setReport]=useState<ImpactReport|null>(null);
  const [busy,setBusy]=useState(false);
  const [error,setError]=useState('');
  const active=useRef<AbortController|null>(null);
  useEffect(()=>()=>{const controller=active.current;active.current=null;controller?.abort();},[]);
  async function retrieve(){
    if(!selected)return;
    active.current?.abort();
    const controller=new AbortController();active.current=controller;
    setReport(null);setError('');setBusy(true);
    const timer=setTimeout(()=>controller.abort(),35000);
    try{
      const res=await fetch(base+'/impact',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({event_id:selected.id}),signal:controller.signal});
      if(!res.ok){let message='Impact service HTTP '+res.status;try{const data=await res.json();if(typeof data.detail==='string')message=data.detail;}catch{}throw Error(message);}
      const data=parseImpact(await res.json(),selected.id);
      if(active.current===controller)setReport(data);
    }catch(e){if(active.current===controller)setError(controller.signal.aborted?'The request timed out. Try again.':'Could not retrieve the impact report. '+(e instanceof Error?e.message:String(e))+' Ensure FastAPI is running and can reach USGS.');}
    finally{clearTimeout(timer);if(active.current===controller)setBusy(false);}
  }
  const shake=report?.products.shakemap[0],pager=report?.products.losspager[0];
  const fullPdf=asset(pager,'onepager.pdf','summary.pdf');
  const mmi=report?.reported_mmi??null;
  const level=report?.pager_alert??null;
  return <section className="service-page impact-page">
    <article className="panel impact-event">
      <div><h2>{selected?.place??'Select an earthquake'}</h2>{selected?<><p>M{selected.mag??'—'} · {selected.depth.toFixed(1)} km deep · {utc(selected.time)}</p><p className="muted">{selected.lat.toFixed(3)}°, {selected.lon.toFixed(3)}° · Event ID: {selected.id}</p><External url={officialUrl(selected.url)}>Official USGS event page</External></>:<p>Choose an event on the map or in the earthquake list to retrieve its official USGS impact products.</p>}</div>
      <div className="impact-actions impact-interactive"><button onClick={onSelectEvent}>{selected?'Change event':'Choose event on map'}</button><button className="primary" disabled={!selected||busy} onClick={()=>void retrieve()}>{busy?'Retrieving…':report?'Refresh report':'Retrieve USGS impact report'}</button></div>
    </article>
    {busy&&<p role="status">Retrieving the latest official USGS products…</p>}{error&&<div className="warning" role="alert">{error}</div>}
    {report&&selected&&<div className="impact-report">
      <div className="impact-report-header"><div><h2>Impact report</h2><p className="muted">Retrieved {utc(report.retrieved_at)} · Event updated {utc(report.event_updated)}</p></div><div className="impact-actions impact-interactive"><button onClick={()=>exportReport(selected,report)}>Download summary</button><button onClick={()=>download('Tremor-Track-impact-'+selected.id+'.json',JSON.stringify({event:selected,report},null,2))}>Export JSON</button><button onClick={()=>window.print()}>Print / save PDF</button></div></div>
      <div className="impact-metrics">
        <article className="panel"><span>USGS PAGER alert</span><strong className={'pager-level pager-'+(level??'unknown')}>{level?level[0].toUpperCase()+level.slice(1):'Unavailable'}</strong><small>Modeled impact category, not confirmed losses</small></article>
        <article className="panel"><span>Reported MMI</span><strong>{mmi===null?'—':mmi.toFixed(1)}</strong><small>Instrumental shaking intensity</small></article>
        <article className="panel"><span>Reported CDI</span><strong>{report.reported_cdi===null?'—':report.reported_cdi.toFixed(1)}</strong><small>Community-reported intensity{report.felt_reports!==null?' · '+report.felt_reports.toLocaleString()+' reports':''}</small></article>
        <article className="panel"><span>Tsunami flag</span><strong>{report.tsunami_flag===1?'Flagged':report.tsunami_flag===0?'Not flagged':'Unavailable'}</strong><small>Not a tsunami warning or all-clear</small></article>
      </div>
      <p className="warning">Impact estimates may change as data are revised. Missing products do not mean zero impact. For official tsunami advisories, consult <a href="https://www.tsunami.gov/" target="_blank" rel="noreferrer">tsunami.gov</a> and local authorities.</p>
      <Scale value={mmi}/>
      <ProductImage key={asset(shake,'intensity.jpg','intensity.png')??'none'} title="ShakeMap — instrumental intensity" description="Official USGS geographic shaking map, where published." url={asset(shake,'intensity.jpg','intensity.png')} zoomable/>
      <ProductMeta product={shake}/>
      <section className="panel">
        <h2>PAGER impact estimates</h2><p>Official modeled loss distributions and estimated exposure. These are probabilistic estimates, not observed casualty counts or confirmed economic damages.</p>
        <ProductMeta product={pager}/>
        {!pager&&<div className="impact-empty">No PAGER product has been published in this event response.</div>}
        {pager&&<><div className="impact-actions">{fullPdf&&<External url={fullPdf}>Open / download official onePAGER PDF</External>}<External url={asset(pager,'pager.xml')}>PAGER XML</External><External url={asset(pager,'json/exposures.json')}>Exposure data (JSON)</External><External url={asset(pager,'json/losses.json')}>Modeled loss data (JSON)</External></div>{!fullPdf&&<p className="muted">OnePAGER PDF unavailable.</p>}</>}
      </section>
      <div className="impact-figures">
        <ProductImage title="Estimated economic losses" description="USGS PAGER economic loss probability histogram." url={asset(pager,'alertecon.png')}/>
        <ProductImage title="Estimated fatalities" description="USGS PAGER fatality probability histogram, not a confirmed count." url={asset(pager,'alertfatal.png')}/>
      </div>
      <ProductImage title="Population exposure" description="USGS map of estimated population exposure to shaking. See onePAGER for the exposure table." url={asset(pager,'exposure.png')}/>
      <article className="panel"><h2>Official source files</h2><div className="impact-actions"><External url={officialUrl(report.official_event)||officialUrl(selected.url)}>USGS event details</External><External url={asset(shake,'grid.xml')}>ShakeMap grid XML</External><External url={asset(pager,'exposure.pdf')}>Exposure map PDF</External><External url={asset(pager,'alertecon.pdf')}>Economic histogram PDF</External><External url={asset(pager,'alertfatal.pdf')}>Fatality histogram PDF</External><External url={asset(pager,'json/alerts.json')}>PAGER alert data</External></div></article>
    </div>}
  </section>
}
