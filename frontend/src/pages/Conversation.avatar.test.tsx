// @vitest-environment jsdom
import React,{forwardRef,useImperativeHandle} from 'react'
import {cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react'
import {afterEach,expect,test,vi} from 'vitest'
import type {TalkingAvatar} from '@interviewflowai/talking-avatar'
import type {Msg} from '../types'
import Conversation from './Conversation'

const harness=vi.hoisted(()=>({
  speak:vi.fn<(audio:Blob)=>Promise<void>>(),stop:vi.fn(),speech:vi.fn(),audio:new Blob(['piper-wav'],{type:'audio/wav'}),finish:undefined as (()=>void)|undefined,
}))
vi.mock('@interviewflowai/talking-avatar/react',()=>({TalkingAvatarView:forwardRef(function MockAvatar(_props:unknown,ref:React.ForwardedRef<TalkingAvatar>){
  useImperativeHandle(ref,()=>({ready:Promise.resolve(),speak:harness.speak,stopSpeaking:harness.stop} as unknown as TalkingAvatar),[])
  return <div data-testid="avatar-view"/>
})}))
vi.mock('../services/api',()=>({
  getMessages:vi.fn(),getTrainer:vi.fn(),speech:vi.fn(),transcribe:vi.fn(),sendMessage:vi.fn(),post:vi.fn(),getTranscript:vi.fn(),
}))
vi.mock('../components/TrainerInsights',()=>({default:()=>null}))
import * as api from '../services/api'

const message:Msg={id:'margaret-1',sequence_number:1,role:'margaret',content:'I would rather wait a little.',created_at:new Date().toISOString(),expression:'calm',meters:{trust:5,comfort:5,anxiety:4,frustration:2,willingness:2}}
afterEach(()=>{cleanup();vi.clearAllMocks();harness.finish=undefined})

test('passes the Piper WAV blob to the avatar once and stops avatar playback on interruption',async()=>{
  vi.mocked(api.getMessages).mockResolvedValue([message]);vi.mocked(api.getTrainer).mockResolvedValue(undefined as never)
  vi.mocked(api.speech).mockResolvedValue({audio:harness.audio,duration_ms:24})
  harness.speak.mockImplementation(()=>new Promise<void>(resolve=>{harness.finish=resolve}))
  harness.stop.mockImplementation(()=>harness.finish?.())
  const view=render(<Conversation sid="s1" onReport={vi.fn()} onTranscript={vi.fn()}/> )
  fireEvent.click(await screen.findByRole('button',{name:'Play reply'}))
  await screen.findByRole('button',{name:'Stop audio'})
  expect(harness.speak).toHaveBeenCalledTimes(1)
  expect(harness.speak).toHaveBeenCalledWith(harness.audio)
  expect(view.container.querySelector('audio')).toBeNull()
  harness.stop.mockClear()
  fireEvent.click(screen.getByRole('button',{name:'Stop audio'}))
  expect(harness.stop).toHaveBeenCalledTimes(1)
  await waitFor(()=>expect(screen.queryByRole('button',{name:'Stop audio'})).toBeNull())
})

test('returns to the listening state after avatar playback completes',async()=>{
  vi.mocked(api.getMessages).mockResolvedValue([message]);vi.mocked(api.getTrainer).mockResolvedValue(undefined as never)
  vi.mocked(api.speech).mockResolvedValue({audio:harness.audio,duration_ms:24})
  harness.speak.mockResolvedValue(undefined)
  render(<Conversation sid="s1" onReport={vi.fn()} onTranscript={vi.fn()}/> )
  fireEvent.click(await screen.findByRole('button',{name:'Play reply'}))
  await waitFor(()=>expect(harness.speak).toHaveBeenCalledWith(harness.audio))
  await waitFor(()=>expect(screen.queryByRole('button',{name:'Stop audio'})).toBeNull())
  expect(screen.getByRole('img',{name:'Margaret avatar: listening'})).toBeTruthy()
})

test('automatically speaks Margaret replies from typed turns through the same avatar path',async()=>{
  const student:Msg={...message,id:'student-1',sequence_number:2,role:'student',content:'What feels worrying?',expression:'uneasy'}
  vi.mocked(api.getMessages).mockResolvedValue([message]);vi.mocked(api.getTrainer).mockResolvedValue(undefined as never)
  vi.mocked(api.sendMessage).mockResolvedValue({student,margaret:message} as never)
  vi.mocked(api.speech).mockResolvedValue({audio:harness.audio,duration_ms:24})
  harness.speak.mockResolvedValue(undefined)
  render(<Conversation sid="s1" onReport={vi.fn()} onTranscript={vi.fn()}/> )
  fireEvent.change(await screen.findByRole('textbox',{name:'Your message'}),{target:{value:'What feels worrying?'}})
  fireEvent.click(screen.getByRole('button',{name:'Send'}))
  await waitFor(()=>expect(api.speech).toHaveBeenCalledWith('s1',message.id))
  await waitFor(()=>expect(harness.speak).toHaveBeenCalledWith(harness.audio))
})
