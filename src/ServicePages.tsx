import {useEffect,useState} from 'react';
import type {Quake} from './data';
import ImpactAssessment from './ImpactAssessment';
export type ServiceView='impact'|'alerts';
export function ServicePages({view,selected,onSelectEvent,alerts,threshold,setThreshold,toggleAlerts}:{view:ServiceView;selected:Quake|null;onSelectEvent:()=>void;alerts:boolean;threshold:number;setThreshold:(n:number)=>void;toggleAlerts:()=>void}){
 const base=(import.meta.env.VITE_API_URL||'/api').replace(/\/$/,'');
 if(view==='impact')return <ImpactAssessment key={selected?.id??'none'} selected={selected} onSelectEvent={onSelectEvent} base={base}/>;
 return <AlertService selected={selected} alerts={alerts} threshold={threshold} setThreshold={setThreshold} toggleAlerts={toggleAlerts} base={base}/>;
}
function AlertService({selected,alerts,threshold,setThreshold,toggleAlerts,base}:{selected:Quake|null;alerts:boolean;threshold:number;setThreshold:(n:number)=>void;toggleAlerts:()=>void;base:string}){
 const [online,setOnline]=useState<boolean|null>(null);
 const [credential]=useState(()=>{try { const existing=localStorage.getItem('tt-browser-key-v1'); if(existing&&/^[a-f0-9]{64}$/.test(existing))return existing; const key=Array.from(crypto.getRandomValues(new Uint8Array(32)),v=>v.toString(16).padStart(2,'0')).join(''); localStorage.setItem('tt-browser-key-v1',key); return key; }catch{return '';}});
 useEffect(()=>{let active=true;fetch(base+'/health',{signal:AbortSignal.timeout(5000)}).then(async r=>{if(!r.ok)throw Error();const d=await r.json();if(active){setOnline(d.status==='ok');}}).catch(()=>{if(active)setOnline(false);});return()=>{active=false;};},[base]);
 const [sid,setSid]=useState('');
 const [lat,setLat]=useState(0),[lon,setLon]=useState(0),[radius,setRadius]=useState(500),[mag,setMag]=useState(5);
 const [busy,setBusy]=useState(false),[result,setResult]=useState(''),[error,setError]=useState(false);
 async function call(path:string,body?:unknown,method?:string){setBusy(true);setResult('');setError(false);try{const r=await fetch(base+path,{method:method??(body===undefined?'GET':'POST'),headers:{'Content-Type':'application/json',...(credential?{Authorization:`Bearer ${credential}`}:{})},body:body===undefined?undefined:JSON.stringify(body),signal:AbortSignal.timeout(60000)});const data=await r.json();if(!r.ok)throw Error(typeof data.detail==='string'?data.detail:JSON.stringify(data));setResult(JSON.stringify(data,null,2));}catch(e){setError(true);setResult(String(e));}finally{setBusy(false);}}
 const disabled=busy||!credential||online===false;
 return <section className="service-page">
 {online===false&&<div className="warning">Connected services are currently unavailable. Live monitoring and historical analytics still work.</div>}

 <><article className="panel"><h2>Browser notifications</h2><p>Post-event notifications while this application is open.</p><div className="toolbar"><label>Magnitude threshold<input type="number" min="0" max="10" step="0.5" value={threshold} onChange={e=>setThreshold(Math.max(0,Math.min(10,+e.target.value)))}/></label><button onClick={toggleAlerts}>{alerts?'Disable alerts':'Enable alerts'}</button></div></article><article className="panel"><h2>Persistent regional subscriptions</h2><p>The running backend collects matching events even when the browser is closed. Subscriptions are private to this browser. Clearing site data removes access; there is no account recovery.</p><div className="toolbar">{selected&&<button onClick={()=>{setLat(selected.lat);setLon(selected.lon);}}>Use selected event location</button>}<label>Latitude<input type="number" min="-90" max="90" value={lat} onChange={e=>setLat(+e.target.value)}/></label><label>Longitude<input type="number" min="-180" max="180" value={lon} onChange={e=>setLon(+e.target.value)}/></label><label>Radius km<input type="number" min="1" max="20000" value={radius} onChange={e=>setRadius(+e.target.value)}/></label><label>Magnitude<input type="number" min="-2" max="10" value={mag} onChange={e=>setMag(+e.target.value)}/></label><button disabled={disabled||Math.abs(lat)>90||Math.abs(lon)>180||radius<=0||radius>20000||mag< -2||mag>10} onClick={()=>void call('/subscriptions',{lat,lon,radius_km:radius,min_mag:mag})}>Save subscription</button></div><div className="toolbar"><button disabled={disabled} onClick={()=>void call('/alerts')}>Alert inbox</button><button disabled={disabled} onClick={()=>void call('/subscriptions')}>List subscriptions</button><input aria-label="Subscription ID" placeholder="Subscription ID" value={sid} onChange={e=>setSid(e.target.value)}/><button disabled={disabled||!sid.trim()} onClick={()=>void call('/subscriptions/'+encodeURIComponent(sid),undefined,'DELETE')}>Delete subscription</button></div></article></>
 {busy&&<p role="status">Request running…</p>}{result&&<article className="panel"><h2>{error?'Request failed':'Response'}</h2><pre className="result" role={error?'alert':'status'}>{result}</pre></article>}
 </section>;
}
