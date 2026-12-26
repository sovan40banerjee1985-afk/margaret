// @vitest-environment jsdom
import {cleanup,fireEvent,render,screen} from '@testing-library/react'
import {afterEach,expect,test,vi} from 'vitest'
import App from './App'

// JSDOM has no WebGL context. Exercise conversation flows with the avatar view isolated.
vi.mock('./components/Avatar',async()=>{
  const React=await import('react')
  return {default:React.forwardRef(function AvatarTestDouble(_props:unknown,ref){
    React.useImperativeHandle(ref,()=>({ready:Promise.resolve(),speak:async()=>{},stopSpeaking:()=>{}} as never),[])
    return <div data-testid="margaret-avatar-test-double">Margaret avatar</div>
  })}
})

const real=globalThis.fetch
afterEach(()=>{cleanup();localStorage.removeItem('margaret-session');vi.unstubAllGlobals()})
const serve=(strip:boolean)=>vi.stubGlobal('fetch',async(url:string,init?:RequestInit)=>{
  // The scripted API test environment has no Piper voice installed; keep this UI test isolated from TTS.
  if(url.includes('/audio'))return new Response(new Blob([],{type:'audio/wav'}),{status:200,headers:{'Content-Type':'audio/wav'}})
  const r=await real('http://127.0.0.1:8765'+url,init)
  if(!strip)return r
  const body=JSON.stringify(await r.json(),(k,v)=>k==='meters'?undefined:v)  // an out-of-date API
  return new Response(body,{status:r.status})
})
const trust=()=>Number(document.querySelector('meter')!.getAttribute('value'))
async function startAndSend(){
  render(<App/>)
  fireEvent.click(await screen.findByText('Start session'))
  await screen.findByText(/the answer is no/)
  const before=trust()
  fireEvent.change(screen.getByLabelText('Your message'),{target:{value:'You need to shower now, you stupid woman.'}})
  fireEvent.click(screen.getByText('Send'))
  await screen.findByText('No, not now.')
  return before
}
test('start, send, reply and state update',async()=>{serve(false);const before=await startAndSend();expect(trust()).toBeLessThan(before)})
test('report shows the score the API calculated',async()=>{serve(false);await startAndSend()
  fireEvent.click(screen.getByText('End and evaluate'))
  await screen.findByText('Explainable Evaluation')
  const version=(await real('http://127.0.0.1:8765/health/live').then(r=>r.json())).evaluator
  expect(version).toBe('evidence-rules-4');await screen.findByText('/ 100');expect(screen.getByLabelText('Explainable evaluation').textContent).toContain('/ 100')
  expect(screen.getByLabelText('Transcript')).toBeTruthy()
  expect(screen.getByText('Download transcript (.txt)')).toBeTruthy()
  fireEvent.click(screen.getByRole('button',{name:/consent/}))
  expect(await screen.findByText('Student message evidence')).toBeTruthy()
  expect(screen.getAllByText(/You need to shower now/).length).toBeGreaterThanOrEqual(2)})
test('does not crash when the API omits meters',async()=>{serve(true);await startAndSend();expect(trust()).toBe(3)})
test('trainer panel renders live state and labels unavailable metrics',async()=>{serve(false);await startAndSend()
  fireEvent.click(screen.getByRole('button',{name:/Trainer Insights/}))
  expect(await screen.findByText('Live state')).toBeTruthy()
  expect(screen.getByText('Memory inspector')).toBeTruthy()
  expect(screen.getAllByText('Not measured').length).toBeGreaterThan(0)
})
