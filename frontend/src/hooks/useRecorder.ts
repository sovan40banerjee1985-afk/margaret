import {useRef,useState} from 'react'
export function useRecorder(onAudio:(b:Blob)=>void,onError:(m:string)=>void){
  const rec=useRef<MediaRecorder|null>(null),[recording,set]=useState(false)
  const toggle=async()=>{
    if(recording){rec.current?.stop();set(false);return}
    try{
      const stream=await navigator.mediaDevices.getUserMedia({audio:true}),chunks:Blob[]=[]
      const r=new MediaRecorder(stream)
      r.ondataavailable=e=>chunks.push(e.data)
      r.onstop=()=>{stream.getTracks().forEach(t=>t.stop());onAudio(new Blob(chunks,{type:r.mimeType}))}
      r.start();rec.current=r;set(true)
    }catch{onError('Microphone access was not available')}
  }
  return {recording,toggle}
}
