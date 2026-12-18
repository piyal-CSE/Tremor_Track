import {z} from 'zod';

export function officialUrl(value:unknown):string|null {
  if(typeof value!=='string'||/[\\\x00-\x20]/.test(value))return null;
  try{const url=new URL(value);return url.protocol==='https:'&&url.hostname==='earthquake.usgs.gov'&&!url.username&&!url.password&&(!url.port||url.port==='443')?url.href:null;}catch{return null;}
}
const nullableNumber=z.number().finite().nullable().optional().transform(v=>v??null);
const alert=z.enum(['green','yellow','orange','red']).nullable().optional().transform(v=>v??null);
const timestamp=z.number().finite().min(0).max(8640000000000000).nullable().optional().transform(v=>v??null);
const product=z.object({updateTime:timestamp,source:z.string().nullable().optional(),links:z.record(z.string(),z.string().nullable()),alertlevel:alert,maxmmi:nullableNumber});
const schema=z.object({event_id:z.string(),reported_mmi:nullableNumber,reported_cdi:nullableNumber,pager_alert:alert,tsunami_flag:z.union([z.literal(0),z.literal(1)]).nullable().optional().transform(v=>v??null),felt_reports:nullableNumber,official_event:z.string().nullable().optional(),event_updated:timestamp,retrieved_at:timestamp,products:z.object({shakemap:z.array(product),losspager:z.array(product)}),note:z.string().optional()});
export type ImpactReport=z.infer<typeof schema>;
export type ImpactProduct=z.infer<typeof product>;
export function parseImpact(value:unknown,eventId:string):ImpactReport{
  const report=schema.parse(value);
  if(report.event_id!==eventId)throw Error('The server returned a different earthquake.');
  return report;
}
export function asset(product:ImpactProduct|undefined,...names:string[]):string|null{
  for(const name of names)for(const key of [name,'download/'+name]){
    const url=officialUrl(product?.links[key]);if(url)return url;
  }
  return null;
}
export const intensityLevels=[
 ['I','Not felt','#e4e9e9'],['II','Weak','#cbdcf2'],['III','Weak','#b9dcf4'],['IV','Light','#a6e4ed'],
 ['V','Moderate','#a8e7ac'],['VI','Strong','#f3ef9c'],['VII','Very strong','#ffd073'],['VIII','Severe','#f5a15e'],
 ['IX','Violent','#e87564'],['X','Extreme','#d84e4e'],['XI','Extreme','#b53e45'],['XII','Extreme','#97343e']
] as const;
export function intensityIndex(n:number|null){return n!==null&&Number.isFinite(n)&&n>=1&&n<=12?Math.round(n)-1:null;}
export function utc(n:number|null|undefined){return n==null?'Unavailable':new Date(n).toISOString().replace('T',' ').slice(0,16)+' UTC';}
