import {useEffect,useRef,useState} from 'react'
import type {TalkingAvatar} from '@interviewflowai/talking-avatar'
import Avatar from '../components/Avatar'
import type {MargaretAvatarStatus} from '../components/Avatar'
import {useRecorder} from '../hooks/useRecorder'
import {useTask} from '../hooks/useTask'
import * as api from '../services/api'
import {DEFAULT_METERS,type Msg,type Report,type Transcript} from '../types'
import type {TrainerData} from '../types'
import TrainerInsights from '../components/TrainerInsights'
export default function Conversation({sid,onReport,onTranscript}:{sid:string;onReport:(r:Report)=>void;onTranscript:(t:Transcript)=>void}){
  const [phase,setPhase]=useState(''),[msgs,setMsgs]=useState<Msg[]>([]),[text,setText]=useState(''),[trainer,setTrainer]=useState<TrainerData>(),[apiMs,setApiMs]=useState<number|null>(null),[sttMs,setSttMs]=useState<number|null>(null),[ttsMs,setTtsMs]=useState<number|null>(null),[trainerLoading,setTrainerLoading]=useState(true)
  const key=useRef(crypto.randomUUID()),avatar=useRef<TalkingAvatar|null>(null),speechRun=useRef(0)
  const {busy,error,run,setError}=useTask()
  const edit=(t:string)=>{setText(t);key.current=crypto.randomUUID()}
  const mic=useRecorder(b=>run(async()=>{setPhase('Processing speech...');try{const result=await api.transcribe(sid,b);setSttMs(result.duration_ms);edit(result.text)}finally{setPhase('')}}),setError)
  const stop=()=>{speechRun.current+=1;avatar.current?.stopSpeaking();setPhase('')}
  useEffect(()=>{run(async()=>{setTrainerLoading(true);try{const [history,insights]=await Promise.all([api.getMessages(sid),api.getTrainer(sid)]);setMsgs(history);setTrainer(insights)}finally{setTrainerLoading(false)}});return stop},[sid])
  const play=(m:Msg)=>run(async()=>{
    stop();const current=speechRun.current
    try{
      const {audio,duration_ms}=await api.speech(sid,m.id);setTtsMs(duration_ms)
      if(current!==speechRun.current)return
      const instance=avatar.current
      if(!instance)throw new Error('Margaret’s 3D avatar is still loading. Please try Play again in a moment.')
      await instance.ready
      if(current!==speechRun.current)return
      setPhase('Margaret is speaking...')
      await instance.speak(audio)
    }catch(error){
      if(current===speechRun.current)throw new Error(`Margaret’s audio could not play: ${(error as Error).message}`)
    }finally{if(current===speechRun.current)setPhase('')}
  })
  const send=()=>run(async()=>{stop();const submitted=text;const requestKey=key.current
    const pending:Msg={id:`pending-${requestKey}`,sequence_number:msgs.length+1,role:'student',content:submitted,created_at:new Date().toISOString(),expression:'uneasy',meters:DEFAULT_METERS}
    setMsgs(m=>[...m,pending]);setPhase('Margaret is thinking...')
    try{const t=await api.sendMessage(sid,submitted,requestKey);setApiMs(t.api_response_ms);setTrainer(t.trainer??await api.getTrainer(sid));setMsgs(m=>[...m.filter(x=>x.id!==pending.id&&x.id!==t.student.id&&x.id!==t.margaret.id),t.student,t.margaret]);if(text===submitted)edit('');setPhase('')
      if(t.margaret.role==='margaret')play(t.margaret)
    }catch(e){try{const [history,insights]=await Promise.all([api.getMessages(sid),api.getTrainer(sid)]);setMsgs(history);setTrainer(insights)}catch{}setPhase('');throw e}})
  const finish=()=>run(async()=>{stop();setPhase('Generating transcript...');try{await api.post(`/sessions/${sid}/end`);onTranscript(await api.getTranscript(sid));onReport(await api.post(`/sessions/${sid}/evaluation`))}finally{setPhase('')}})
  const stopped=msgs.some(m=>m.role==='system'),last=[...msgs].reverse().find(m=>m.role==='margaret')
      const meters=last?last.meters:DEFAULT_METERS
      const face=[...msgs].reverse().find(m=>m.role==='margaret')?.expression??'uneasy'
  const avatarStatus:MargaretAvatarStatus=stopped?'finished':phase==='Margaret is speaking...'? 'speaking':phase==='Margaret is thinking...'? 'thinking':msgs.length?'listening':'idle'
  return <div className="conversation-layout"><div className="conversation-main"><Avatar ref={avatar} status={avatarStatus} onError={e=>setError(`Margaret’s avatar could not load: ${e.message}`)}/>
        <p>Looking {face} | Trust <meter min={1} max={10} value={meters.trust}/> | Comfort <meter min={1} max={10} value={meters.comfort}/></p>
        {stopped&&<p role="alert">Safety stop: please contact your trainer.</p>}
    <section aria-label="Conversation history"><h2>Conversation history</h2><div aria-live="polite">{msgs.map(m=><p key={m.id} className={m.role}>{m.content}{m.role==='margaret'&&<> <button onClick={()=>play(m)} aria-label="Play reply">Play</button></>}</p>)}<p role="status">{mic.recording?'Listening...':phase}</p></div></section>
    {error&&<p role="alert">{error}</p>}
    <textarea aria-label="Your message" value={text} maxLength={1000} onChange={e=>edit(e.target.value)}/>
    <button disabled={busy||stopped||mic.recording||!text.trim()} onClick={send}>Send</button> <button disabled={busy||stopped} onClick={mic.toggle}>{mic.recording?'Stop recording':'Speak'}</button> <button disabled={busy||mic.recording} onClick={finish}>End and evaluate</button>{phase==='Margaret is speaking...'&&<button onClick={stop}>Stop audio</button>}</div><TrainerInsights data={trainer} apiMs={apiMs} sttMs={sttMs} ttsMs={ttsMs} loading={trainerLoading}/></div>
}
