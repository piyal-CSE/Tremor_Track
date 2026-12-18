import {describe,expect,it} from 'vitest';
import {asset,intensityIndex,officialUrl,parseImpact} from './impact';
const base='https://earthquake.usgs.gov/product/';
const fixture={event_id:'fixture',reported_mmi:6.2,reported_cdi:null,pager_alert:'yellow',tsunami_flag:0,products:{shakemap:[{links:{'download/intensity.jpg':base+'intensity.jpg'}}],losspager:[{links:{'onepager.pdf':base+'onepager.pdf','alertfatal.png':'https://evil.example/fatal.png'}}]}};
describe('official impact products',()=>{
 it('preserves zero flags and missing fields separately',()=>{
  const r=parseImpact(fixture,'fixture');expect(r.tsunami_flag).toBe(0);expect(r.reported_cdi).toBeNull();expect(r.felt_reports).toBeNull();expect(r.pager_alert).toBe('yellow');
 });
 it('resolves both root and download product paths, rejects non-USGS URLs',()=>{
  const r=parseImpact(fixture,'fixture');expect(asset(r.products.shakemap[0],'intensity.jpg')).toBe(base+'intensity.jpg');expect(asset(r.products.losspager[0],'onepager.pdf')).toBe(base+'onepager.pdf');expect(asset(r.products.losspager[0],'alertfatal.png')).toBeNull();
  for(const v of ['http://earthquake.usgs.gov/a','https://earthquake.usgs.gov.evil.example/a','https://user@earthquake.usgs.gov/a','javascript:alert(1)'])expect(officialUrl(v)).toBeNull();
 });
 it('rejects a mismatched event response and maps reported intensity safely',()=>{
  expect(()=>parseImpact(fixture,'different')).toThrow();expect(intensityIndex(6.2)).toBe(5);expect(intensityIndex(null)).toBeNull();expect(intensityIndex(0)).toBeNull();
 });
});
