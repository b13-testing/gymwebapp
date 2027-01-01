export const fresh=()=>({version:1,foods:[],diary:[],sets:[],weights:[],recipes:[],programs:[],goals:{kcal:2200,protein:140,carbs:250,fat:70}});
export const date=()=>new Date(Date.now()-new Date().getTimezoneOffset()*60000).toISOString().slice(0,10);
export const id=()=>crypto.randomUUID();
export function oneRM(w,r){if(!Number.isFinite(w)||w<=0||!Number.isInteger(r)||r<1||r>10)return null;return {epley:r===1?w:w*(1+r/30),brzycki:w*36/(37-r)}}
export function scale(n,g){return Object.fromEntries(Object.entries(n).map(([k,v])=>[k,v===null?null:v*g/100]))}
export function totals(rows){let out={};for(const row of rows)for(const [k,v] of Object.entries(row.nutrients)){if(v!==null)out[k]=(out[k]||0)+v}return out}
export function latest(rows){let m=new Map;for(const r of rows){let key=[r.dataType,r.description.trim().toLowerCase(),r.gtinUpc||'',r.brandOwner||''].join('|');let old=m.get(key);if(!old||String(r.publicationDate||'')>String(old.publicationDate||''))m.set(key,r)}return [...m.values()]}
export function validate(s){if(!s||s.version!==1||!s.goals)throw Error('Unsupported backup');for(const k of ['foods','diary','sets','weights','recipes','programs'])if(!Array.isArray(s[k])||s[k].some(x=>!x||typeof x!=='object'||typeof x.id!=='string'))throw Error('Invalid '+k);return s}
