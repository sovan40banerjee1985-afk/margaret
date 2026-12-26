import {forwardRef} from 'react'
import {TalkingAvatarView} from '@interviewflowai/talking-avatar/react'
import type {TalkingAvatar} from '@interviewflowai/talking-avatar'

export type MargaretAvatarStatus='idle'|'listening'|'thinking'|'speaking'|'finished'

const labels:Record<MargaretAvatarStatus,string>={
  idle:'Ready',listening:'Listening',thinking:'Thinking',speaking:'Speaking',finished:'Session finished',
}

const Avatar=forwardRef<TalkingAvatar,{status:MargaretAvatarStatus;onError:(error:Error)=>void}>(function Avatar({status,onError},ref){
  return <figure className="margaret-avatar" aria-label="Margaret, three-dimensional elderly-care training avatar">
    <div className="margaret-avatar-stage" role="img" aria-label={`Margaret avatar: ${labels[status].toLowerCase()}`}>
      <TalkingAvatarView
        ref={ref}
        avatarUrl="/margaret-3d.glb"
        modelUrl="/talking-avatar-viseme-model.bin"
        status={status==='thinking'?'thinking':'listening'}
        onError={onError}
        className="margaret-avatar-canvas"
      />
    </div>
    <figcaption><span className={`avatar-status-dot ${status}`} />Margaret · {labels[status]}</figcaption>
  </figure>
})

export default Avatar
