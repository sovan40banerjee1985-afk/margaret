import {useState} from 'react'
import type {Scenario} from '../types'
import Lab from './Lab'
export default function Home({list,busy,onStart}:{list:Scenario[];busy:boolean;onStart:(id:string)=>void;onOpenLab?:()=>void}){
  const [labOpen,setLabOpen]=useState(false)
  return <><p>Practise a difficult care conversation with dignity and consent.</p><details className="home-lab" onToggle={event=>setLabOpen(event.currentTarget.open)}><summary>Open Margaret Training Laboratory</summary>{labOpen&&<Lab scenarios={list}/>}</details>{list.map(s=><section key={s.id}>
    <h2>{s.name}</h2><p>{s.description}</p><p>{s.objective}</p><button disabled={busy} onClick={()=>onStart(s.id)}>Start session</button></section>)}</>
}
