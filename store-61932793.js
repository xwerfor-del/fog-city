// Downloads the game in small pieces, several at once. Every finished piece is kept on the device, so a cut connection or a reload carries on from where it stopped.
const late=(p,ms)=>Promise.race([p,new Promise((_,no)=>setTimeout(()=>no(Error('timeout')),ms))]);
// some phones never answer when storage is opened, so it only gets a few seconds
const db=late(new Promise((ok,no)=>{const q=indexedDB.open('fog-city',2);q.onupgradeneeded=()=>{const d=q.result;if(d.objectStoreNames.contains('f'))d.deleteObjectStore('f');if(!d.objectStoreNames.contains('p'))d.createObjectStore('p')};q.onsuccess=()=>{q.result.onversionchange=()=>q.result.close();ok(q.result)};q.onerror=()=>no(q.error)}),3000).catch(()=>null);
const ask=(d,mode,fn)=>late(new Promise((ok,no)=>{const t=d.transaction('p',mode),q=fn(t.objectStore('p'));t.oncomplete=()=>ok(q&&q.result);t.onerror=t.onabort=()=>no(t.error)}),8000);
let dead=false;
const piece=async(name,size,on,say)=>{const d=dead?null:await db;if(d)try{const b=await ask(d,'readonly',s=>s.get(name));if(b&&b.byteLength===size){on(size);return b}}catch(e){if(e.message==='timeout')dead=true}
 for(let n=0;;n++){let got=0,t;const c=new AbortController(),arm=()=>{clearTimeout(t);t=setTimeout(()=>c.abort(),20000)};try{arm();const a=await fetch('p/'+name,{signal:c.signal});if(!a.ok)throw Error('الملف ما وصل ('+a.status+')');const r=a.body.getReader(),p=[];for(;;){const{done,value}=await r.read();if(done)break;arm();p.push(value);got+=value.length;on(value.length)}clearTimeout(t);if(got!==size)throw Error('قطعة ناقصة');
   const b=await new Blob(p).arrayBuffer();say('');if(d&&!dead)ask(d,'readwrite',s=>s.put(b,name)).catch(()=>{});return b}
  catch(e){clearTimeout(t);on(-got);say(e.message&&/[\u0600-\u06ff]/.test(e.message)?e.message+'، عم جرّب من جديد':'النت ضعيف أو مقطوع، عم جرّب من جديد');await new Promise(r=>setTimeout(r,Math.min(8000,800*(n+1))))}}};
export async function load(list,on,say=()=>{}){const out=[];let i=0;await Promise.all([0,1,2,3].map(async()=>{while(i<list.length){const k=i++;out[k]=await piece(list[k][0],list[k][1],on,say)}}));return new Blob(out)}
// pieces of older versions are thrown away once everything new is in place
export async function tidy(keep){const d=await db;if(!d||dead)return;try{const s=new Set(keep);for(const k of await ask(d,'readonly',s=>s.getAllKeys()))if(!s.has(k))await ask(d,'readwrite',q=>q.delete(k))}catch(e){}}
