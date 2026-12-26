import {useState} from 'react'
export function useTask(){
  const [busy,setBusy]=useState(false),[error,setError]=useState('')
  const run=async(f:()=>Promise<unknown>)=>{setBusy(true);setError('');try{await f()}catch(e){setError((e as Error).message)}finally{setBusy(false)}}
  return {busy,error,run,setError}
}
