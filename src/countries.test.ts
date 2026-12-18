import {describe,expect,it} from 'vitest';
import {findCountry,inCountry} from './countries';
describe('country search',()=>{
 it('resolves country names and common aliases',()=>{
   expect(findCountry(' JAPAN ')?.properties.name).toBe('Japan');
   expect(findCountry('USA')?.properties.name).toBe('United States of America');
   expect(findCountry('not a country')).toBeUndefined();
 });
 it('matches coordinates within a country without relying on place text',()=>{
   const japan=findCountry('Japan')!;
   expect(inCountry(japan,138,36)).toBe(true);
   expect(inCountry(japan,-70,-30)).toBe(false);
 });
});
