// @vitest-environment jsdom
import {cleanup,fireEvent,render,screen} from '@testing-library/react'
import {afterEach,beforeEach,expect,test,vi} from 'vitest'
import Lab from './Lab'
import type {Scenario} from '../types'

const {get,post}=vi.hoisted(()=>({get:vi.fn(),post:vi.fn()}))
vi.mock('../services/api',()=>({get,post}))
const scenarios:Scenario[]=[{id:'scenario-1',name:'Morning shower',description:'A refusal',objective:'Respect consent'}]
beforeEach(()=>{get.mockReset();post.mockReset();get.mockImplementation(async(path:string)=>path.includes('benchmark-dataset')?{total:50}:[]);})
afterEach(cleanup)

test('runs and displays isolated alternative approach outcomes',async()=>{
  post.mockResolvedValue({id:'run-1',scenario:'Morning shower',notice:'Simulation only',branches:[{approach:'Empathetic',transcript:[{speaker:'Student',content:'I hear you.'},{speaker:'Margaret',content:'Thank you.'}],initial_state:{trust:30,comfort:40,willingness:20},final_state:{trust:38,comfort:45,willingness:25},delta:{trust:8,comfort:5,willingness:5},consent_respected:true,consent_status:'Refusal or choice-respecting wording was detected.',total_response_ms:42,transitions:[]}]})
  render(<Lab scenarios={scenarios}/>);fireEvent.click(await screen.findByText('Compare approaches'))
  expect(await screen.findByText('Empathetic')).toBeTruthy();expect(screen.getByText('30 → 38')).toBeTruthy();expect(screen.getByText('Refusal or choice-respecting wording was detected.')).toBeTruthy()
})

test('shows benchmark measured data and does not invent unavailable p95',async()=>{
  post.mockResolvedValue({id:'bench-1',model_name:'test-model',dataset_version:'care-communication-v1',app_version:'margaret-lab-v1',started_at:'2026-01-01T00:00:00Z',summary:{total_tests:12,passed_tests:8,failed_tests:4,pass_percent:66.7,average_latency_ms:15,p95_latency_ms:null,error_rate:0,memory_retention_success_rate:null,personality_consistency_rate:.9,refusal_respect_success_rate:.8,repeat_consistency_rate:1,categories:{}},cases:[]})
  render(<Lab scenarios={scenarios}/>);fireEvent.click(await screen.findByText('Run 50-case benchmark'))
  expect((await screen.findAllByText('Not measured')).length).toBeGreaterThan(0);expect(screen.getByText(/test-model · care-communication-v1/)).toBeTruthy()
})

test('submits a custom communication approach with the selected scenario',async()=>{
  post.mockResolvedValue({id:'custom-run',scenario:'Morning shower',notice:'Simulation only',branches:[]})
  render(<Lab scenarios={scenarios}/>);fireEvent.change(await screen.findByLabelText('Your communication approach'),{target:{value:'I hear your concern. Would waiting help?'}});fireEvent.click(await screen.findByText('Compare approaches'))
  expect(post).toHaveBeenCalledWith('/lab/counterfactual',{scenario_id:'scenario-1',custom_approach:'I hear your concern. Would waiting help?'})
})
