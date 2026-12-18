import type {FeatureCollection,Polygon,MultiPolygon,Feature} from 'geojson';
import {world} from './world';
export type Country=Feature<Polygon|MultiPolygon,{name:string}>;
export const countries=(world as FeatureCollection<Polygon|MultiPolygon,{name:string}>).features.slice().sort((a,b)=>a.properties.name.localeCompare(b.properties.name));
const normalize=(s:string)=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().trim();
const aliases:Record<string,string>={'usa':'United States of America','us':'United States of America','united states':'United States of America','uk':'United Kingdom','great britain':'United Kingdom','south sudan':'S. Sudan','north macedonia':'Macedonia','czech republic':'Czechia','dominican republic':'Dominican Rep.','uae':'United Arab Emirates'};
export function findCountry(s:string){const key=normalize(s);return countries.find(c=>normalize(c.properties.name)===normalize(aliases[key]??key));}
function inRing(x:number,y:number,ring:number[][]){let inside=false;for(let i=0,j=ring.length-1;i<ring.length;j=i++){const [a,b]=ring[i],[c,d]=ring[j];const cross=(x-a)*(d-b)-(y-b)*(c-a);if(Math.abs(cross)<1e-9&&x>=Math.min(a,c)&&x<=Math.max(a,c)&&y>=Math.min(b,d)&&y<=Math.max(b,d)&&(a!==c||b!==d))return true;if((b>y)!==(d>y)&&x<(c-a)*(y-b)/(d-b)+a)inside=!inside;}return inside;}
export function inCountry(country:Country,lon:number,lat:number){const g=country.geometry;const polygons=g.type==='Polygon'?[g.coordinates]:g.coordinates;return polygons.some(p=>inRing(lon,lat,p[0])&&!p.slice(1).some(r=>inRing(lon,lat,r)));}
