import {useState} from 'react'
import type {TrainerData} from '../types'

const scores=['trust','comfort','anxiety','frustration','willingness'] as const
const title=(value:string)=>value[0].toUpperCase()+value.slice(1)
const measured=(value:number|null|undefined)=>value==null?'Not measured':`${Math.round(value)} ms`
export default function TrainerInsights({data,apiMs,sttMs,ttsMs,loading}:{data?:TrainerData;apiMs:number|null;sttMs:number|null;ttsMs:number|null;loading:boolean}){
  const [open,setOpen]=useState(false)
  const state=data?.state, latest=data?.latest_change
  return <aside className={`trainer-panel${open?' trainer-open':''}`}>
    <button className="trainer-toggle" aria-expanded={open} onClick={()=>setOpen(v=>!v)}><span>Trainer Insights</span><span>{open?'−':'+'}</span></button>
    {open&&<div className="trainer-content">
      {loading&&!data?<p role="status">Loading trainer data…</p>:<>
        <section><h3>Conversation statistics</h3>{data?.statistics?<dl className="trainer-performance"><dt>Student turns</dt><dd>{data.statistics.student_turns}</dd><dt>Margaret replies</dt><dd>{data.statistics.margaret_turns}</dd><dt>Total messages</dt><dd>{data.statistics.message_count}</dd><dt>Elapsed time</dt><dd>{Math.floor(data.statistics.duration_seconds/60)}m {data.statistics.duration_seconds%60}s</dd><dt>Session status</dt><dd>{data.statistics.session_status}</dd></dl>:<p className="trainer-muted">Statistics unavailable.</p>}</section>
        <section><h3>Live state</h3><div className="trainer-metrics">{scores.map(k=>{const value=state?.[k];const delta=latest?.changes?.[k];return <article className={`trainer-card state-${k}`} key={k}><div><strong>{title(k)}</strong><span>{value==null?'—':`${value}/10`}</span></div><progress max={10} value={value??0}/>{delta?<small>{delta.previous} → {delta.current}</small>:<small>No change recorded</small>}</article>})}</div>
        <p className="trainer-reason"><strong>Latest state change</strong><br/>{latest?.reason??'No state change has been recorded yet.'}</p></section>
        <section><h3>Recent state changes</h3>{data?.history.length?data.history.slice().reverse().map((item,i)=><div className="trainer-history" key={`${item.sequence_number}-${i}`}><span>{Object.keys(item.changes).length?Object.entries(item.changes).map(([k,v])=>`${title(k)} ${v.previous} → ${v.current}`).join(' · '):'No state change'}</span><small>{item.reason}</small></div>):<p className="trainer-muted">No completed turns yet.</p>}</section>
        <section><h3>Memory inspector</h3>{data?.facts.length?data.facts.slice().reverse().map((fact,i)=><details className="trainer-fact" key={`${fact.learned_at}-${i}`}><summary>{title(fact.category)} · {fact.status}</summary><p>{fact.content}</p><small>Learned {new Date(fact.learned_at).toLocaleString()} · {fact.origin} · from {fact.speaker}</small></details>):<p className="trainer-muted">No stored facts retrieved for this session. Prior-session facts are not available in the current memory service.</p>}</section>
        <section><h3>Performance</h3><dl className="trainer-performance"><dt>API response / total</dt><dd>{measured(apiMs)}</dd><dt>LLM generation</dt><dd>{measured(data?.performance.llm_generation_ms)}</dd><dt>LLM classification</dt><dd>{measured(data?.performance.llm_classification_ms)}</dd><dt>Database</dt><dd>{measured(data?.performance.database_ms)}</dd><dt>STT request</dt><dd>{measured(sttMs)}</dd><dt>TTS request</dt><dd>{measured(ttsMs)}</dd><dt>Model</dt><dd>{data?.performance.model_name??'Not measured'}</dd><dt>Inference</dt><dd>{data?.performance.inference??'Not measured'}</dd></dl></section>
        <section><h3>Latest benchmark (historical)</h3>{data?.latest_benchmark?<><p className="trainer-muted">{data.latest_benchmark.model_name} · {data.latest_benchmark.dataset_version} · {new Date(data.latest_benchmark.started_at).toLocaleString()}</p><p>{String(data.latest_benchmark.summary.passed_tests??'—')} / {String(data.latest_benchmark.summary.total_tests??'—')} passed · {data.latest_benchmark.summary.pass_percent==null?'Not measured':`${String(data.latest_benchmark.summary.pass_percent)}%`}</p></>:<p className="trainer-muted">No completed benchmark run.</p>}</section>
        <section><h3>Session evaluation evidence</h3>{data?.session_evaluation?<><p>Overall {data.session_evaluation.overall_score} / 100</p>{Object.entries(data.session_evaluation.criterion_scores).map(([criterion,value])=><details className="trainer-fact" key={criterion}><summary>{title(criterion)} · {value.score==null?'Not assessed':`${value.score}/5`}</summary><p>{value.explanation}</p>{value.evidence.map((e,i)=><blockquote key={`${e.sequence_number}-${i}`}>Message {e.sequence_number} · {new Date(e.timestamp).toLocaleString()}<br/>“{e.quote}”</blockquote>)}</details>)}</>:<p className="trainer-muted">This session has not been evaluated yet.</p>}</section>
      </>}
    </div>}
  </aside>
}
