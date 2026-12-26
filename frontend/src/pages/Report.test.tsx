// @vitest-environment jsdom
import {fireEvent,render,screen} from '@testing-library/react'
import {expect,test,vi} from 'vitest'
import ReportPage from './Report'

test('opens criterion evidence and navigates to its original transcript message',()=>{
  const report={overall_score:80,feedback:'Good consent.',strengths:['consent'],improvement_areas:[],evidence:[],criterion_scores:{consent:{score:4,explanation:'Permission was sought.',improvement:'Continue asking.',missing_evidence:false,evidence:[{message_id:'m-1',sequence_number:2,timestamp:'2026-01-01T10:00:00Z',quote:'Would you prefer to wait?',kind:'positive',explanation:'This asks for Margaret’s preference.',note:''}]}}}
  const transcript={session_id:'s-1',started_at:'2026-01-01T09:00:00Z',ended_at:'2026-01-01T10:00:00Z',duration_seconds:60,status:'completed',messages:[{id:'m-0',sequence_number:1,speaker:'Margaret',content:'No, not now.',timestamp:'2026-01-01T09:30:00Z'},{id:'m-1',sequence_number:2,speaker:'Student',content:'Would you prefer to wait?',timestamp:'2026-01-01T10:00:00Z'}]}
  const scroll=vi.fn();Element.prototype.scrollIntoView=scroll
  render(<ReportPage report={report} transcript={transcript}/>);fireEvent.click(screen.getByRole('button',{name:/consent/}))
  fireEvent.click(screen.getByText('Go to transcript message 2'))
  expect(scroll).toHaveBeenCalled();expect(document.getElementById('transcript-seq-2')?.className).toBe('transcript-highlight')
})
