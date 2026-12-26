import {DEFAULT_METERS,type Msg,type TrainerData,type Transcript} from '../types'
async function call(path:string,init?:RequestInit){
  const r=await fetch('/api/v1'+path,init)
  if(!r.ok){const j=await r.json().catch(()=>({}));throw new Error(typeof j.detail==='string'?j.detail:'Request failed')}
  return r
}
export const get=<T,>(p:string):Promise<T>=>call(p).then(r=>r.json())
export const post=<T,>(p:string,body?:unknown,key?:string):Promise<T>=>call(p,{method:'POST',headers:{'Content-Type':'application/json',...(key&&{'Idempotency-Key':key})},body:body?JSON.stringify(body):undefined}).then(r=>r.json())
export const transcribe=async(sid:string,audio:Blob):Promise<{text:string;duration_ms:number}>=>{const start=performance.now();const r=await call(`/sessions/${sid}/voice`,{method:'POST',headers:{'Content-Type':'application/octet-stream'},body:audio});const data=await r.json();return{...data,duration_ms:Math.round(performance.now()-start)}}
export const speech=async(sid:string,id:string)=>{const start=performance.now();const r=await call(`/sessions/${sid}/messages/${id}/audio`);const audio=await r.blob();return{audio,duration_ms:Math.round(performance.now()-start)}}
// Every message entering the UI passes through here, so components can rely on a complete shape.
function toMsg(m:Msg):Msg{
  if(!m.meters) console.warn('API response has no meters: the API is out of date. Run: docker compose up --build')
  return {...m,expression:m.expression??'uneasy',meters:{...DEFAULT_METERS,...m.meters}}
}
export const getMessages=async(sid:string)=>{const all:Msg[]=[];let offset=0;for(;;){const page=await get<Msg[]>(`/sessions/${sid}/messages?offset=${offset}&limit=200`);all.push(...page.map(toMsg));if(page.length<200) return all;offset+=page.length}}
export const getTranscript=(sid:string)=>get<Transcript>(`/sessions/${sid}/transcript`)
export const getTrainer=(sid:string)=>get<TrainerData>(`/sessions/${sid}/trainer`)
export const sendMessage=async(sid:string,content:string,key:string)=>{const start=performance.now();const t=await post<{student:Msg;margaret:Msg;trainer?:TrainerData}>(`/sessions/${sid}/messages`,{content},key);return{student:toMsg(t.student),margaret:toMsg(t.margaret),trainer:t.trainer,api_response_ms:Math.round(performance.now()-start)}}
