import {lazy,Suspense,useEffect,useState} from 'react'
import Home from './pages/Home'
import ReportPage from './pages/Report'
import {useTask} from './hooks/useTask'
import * as api from './services/api'
import type {Report,Scenario,Transcript} from './types'
const Conversation=lazy(()=>import('./pages/Conversation'))
export default function App(){
  const [list,setList]=useState<Scenario[]>([]),[sid,setSid]=useState(()=>localStorage.getItem('margaret-session')??''),[report,setReport]=useState<Report>(),[transcript,setTranscript]=useState<Transcript>()
  const {busy,error,run}=useTask()
  useEffect(()=>{run(async()=>{setList(await api.get('/scenarios'));if(sid){const s=await api.get<{status:string}>(`/sessions/${sid}`);if(s.status!=='active'){setTranscript(await api.getTranscript(sid));setReport(await api.get(`/sessions/${sid}/evaluation`))}}})},[])
  const start=(id:string)=>run(async()=>{const next=(await api.post<{id:string}>('/sessions',{scenario_id:id})).id;localStorage.setItem('margaret-session',next);setTranscript(undefined);setReport(undefined);setSid(next)})
  return <main><h1>Margaret</h1>{error&&<p role="alert">{error}</p>}
    {transcript?<ReportPage report={report} transcript={transcript}/>:sid?<Suspense fallback={<p role="status">Loading Margaret’s 3D avatar…</p>}><Conversation sid={sid} onReport={setReport} onTranscript={setTranscript}/></Suspense>:<Home list={list} busy={busy} onStart={start}/>}</main>
}
