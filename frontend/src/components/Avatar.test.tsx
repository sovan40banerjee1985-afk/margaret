// @vitest-environment jsdom
import {cleanup,render} from '@testing-library/react'
import {afterEach,expect,test,vi} from 'vitest'
import Avatar from './Avatar'

afterEach(cleanup)
vi.mock('@interviewflowai/talking-avatar/react',()=>({TalkingAvatarView:({status,avatarUrl,modelUrl}:{status:string;avatarUrl:string;modelUrl:string})=><div data-testid="avatar-engine" data-status={status} data-avatar={avatarUrl} data-model={modelUrl}/> }))
test('renders the local 3D avatar and maps idle, listening, thinking and finished states safely',()=>{
  const view=render(<Avatar status="idle" onError={vi.fn()}/>),engine=view.getByTestId('avatar-engine')
  expect(engine.getAttribute('data-avatar')).toBe('/margaret-3d.glb')
  expect(engine.getAttribute('data-model')).toBe('/talking-avatar-viseme-model.bin')
  expect(engine.getAttribute('data-status')).toBe('listening')
  expect(view.getByText(/Ready/)).toBeTruthy()
  view.rerender(<Avatar status="thinking" onError={vi.fn()}/>);
  expect(engine.getAttribute('data-status')).toBe('thinking')
  view.rerender(<Avatar status="speaking" onError={vi.fn()}/>);
  expect(engine.getAttribute('data-status')).toBe('listening')
  expect(view.getByText(/Speaking/)).toBeTruthy()
  view.rerender(<Avatar status="finished" onError={vi.fn()}/>);
  expect(view.getByText(/Session finished/)).toBeTruthy()
})
