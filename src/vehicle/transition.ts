import {
  AddEquation, ConstantAlphaFactor, CustomBlending, FramebufferTexture, MathUtils,
  OneMinusConstantAlphaFactor, ShaderMaterial, Spherical, Vector2, Vector3,
  type WebGLRenderer,
} from 'three'
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js'
import type { Assembly, Pose } from './mechanics'
import { rearCarrier } from './explosion'

export type Shot = { center:Vector3, view:Vector3, distance:number }
export type Cut = 'enter'|'exit'|'explode'|'assemble'|'switch'|'focus'

export function sequence(previous:Pose,next:Pose):Cut {
  if (!previous.part&&next.part)return 'enter'
  if (previous.part&&!next.part)return 'exit'
  if (next.part!==previous.part)return 'switch'
  if (next.exploded!==previous.exploded)return next.exploded?'explode':'assemble'
  return 'focus'
}
export function duration(kind:Cut,detail:boolean){
  switch(kind){
    case 'enter':return 1490
    case 'exit':return 1250
    case 'switch':return 860
    case 'focus':return 640
    case 'assemble':return detail?840:1080
    case 'explode':return detail?960:1250
  }
}

// Keep the endpoints stationary, including when playing backwards.
export function ease(at:number,from=0,to=1){
  const t=MathUtils.clamp((at-from)/(to-from),0,1)
  return t*t*t*(t*(t*6-15)+10)
}
const isolatedAt=.51
export function visibility(kind:Cut,t:number){
  if(kind==='enter')return ease(t,.215,isolatedAt)
  if(kind==='exit')return 1-ease(1-t,.215,isolatedAt)
  return ease(t,.135,.78)
}

// Outer covers and fasteners move first. Keep parts on their real axes
// throughout the shot. The schedule runs in reverse during reassembly.
export function lane(g:Assembly,whole=false){
  const {component:name,system,part}=g.data
  if(whole&&part==='headlights')return .27
  // Both the displacement and its easing must match the supporting panel.
  if(whole&&rearCarrier(name))return .34
  if(part==='frontBumper'||part==='rearBumper'){
    if(name.endsWith('reinforcement'))return 1
    if(name.endsWith('absorber'))return .71
    // Keep the inserts and cover on one clock so the relative pull
    // stays aligned with the sockets when leaving an exploded overview.
    if(whole)return 0
    return name.endsWith('bumper')||name.startsWith('Front insert ') ? .34 : 0
  }
  if(/^(Wheel cover|Lug nuts|Headlight cover|Roof rail|Belt guard|Park brake|Fuse box lid)/.test(name))return 0
  if(/^(Bonnet|Tire|Grille|Light guide|Front bumper|Rear bumper|Air box lid|Caliper|Brake hose)/.test(name))return .16
  if(/^(Steel wheel|Rim|Projector|Outer pad|Air filter|Oil filter|Liftgate|Alternator|Coil)/.test(name))return .34
  if(/^(Inner pad|Reflector|Disc|Intake|Spark plug)/.test(name))return .55
  if(/^(Hub|LED|Crankcase|Transmission|Air box lower)/.test(name))return 1
  if(system==='body')return .33
  if(system==='drivetrain')return .87
  return .72
}
export function travel(kind:Cut,t:number,order:number,component?:string){
  const reverse=kind==='exit'||kind==='assemble'
  const at=reverse?1-t:t
  const depart=kind==='enter'||kind==='exit'
  // Don't pull either half free while its panel can still be seen through
  // the dissolve. Re-seat both before the car becomes visible on return.
  if(depart&&component&&rearCarrier(component)){
    const amount=ease(at,isolatedAt,.965)
    return reverse?1-amount:amount
  }
  const amount=depart?ease(at,.36+order*.19,.817+order*.183):
    kind==='switch'?ease(at,.08+order*.12,.85+order*.15):
    ease(at,.043+order*.275,.742+order*.258)
  return reverse?1-amount:amount
}

const sphere=new Spherical()
const lerp=MathUtils.lerp
function angle(from:number,to:number,t:number){
  const diff=to-from
  return from+Math.atan2(Math.sin(diff),Math.cos(diff))*t
}
const dolly=(a:number,b:number,k:number)=>a*Math.pow(b/a,k)

/** Blend two partial camera moves through an intermediate framing. Angles
 * live on the orbit sphere and distance changes in stops, so a move from
 * the rear to the front never passes through the center of the vehicle. */
export function flight(start:Shot,end:Shot,kind:Cut,via?:Shot){
  const reverse=kind==='exit'
  const a=reverse?end:start, b=reverse?start:end
  const from=new Spherical().setFromVector3(a.view)
  const to=new Spherical().setFromVector3(b.view)
  const through=via&&new Spherical().setFromVector3(via.view)
  const point=new Vector3()
  const direction=new Vector3()
  return (time:number,center:Vector3,position:Vector3)=>{
    const t=reverse?1-time:time
    let distance:number
    if(via&&through){
      const approach=ease(t,0,.63)
      const peel=ease(t,.35,1)
      point.lerpVectors(a.center,via.center,approach)
      center.lerpVectors(point,b.center,peel)
      sphere.theta=angle(angle(from.theta,through.theta,approach),to.theta,peel)
      sphere.phi=lerp(lerp(from.phi,through.phi,approach),to.phi,peel)
      distance=dolly(dolly(a.distance,via.distance,approach),b.distance,peel)
    }else{
      const k=ease(t)
      const orbit=(kind==='explode'||kind==='assemble')?Math.sin(Math.PI*k)*.055:0
      center.lerpVectors(a.center,b.center,k)
      sphere.theta=angle(from.theta,to.theta,k)+orbit
      sphere.phi=lerp(from.phi,to.phi,k)-orbit*.45
      distance=dolly(a.distance,b.distance,k)
    }
    sphere.radius=1
    direction.setFromSpherical(sphere)
    position.copy(center).addScaledVector(direction,distance)
  }
}

/** Crossfade two depth-tested passes from exactly the same camera. This
 * avoids ghosting through metal, re-sorting 1000 transparent surfaces or
 * reading pixels back to the CPU. Both passes continue to move in 3D. */
export function compositor(renderer:WebGLRenderer){
  const size=new Vector2()
  let image:FramebufferTexture|undefined
  const blend=new ShaderMaterial({
    depthWrite:false,depthTest:false,transparent:true,toneMapped:false,
    blending:CustomBlending,blendSrc:ConstantAlphaFactor,blendDst:OneMinusConstantAlphaFactor,
    blendEquation:AddEquation,
    uniforms:{previous:{value:null}},
    vertexShader:'varying vec2 coord; void main(){coord=uv; gl_Position=vec4(position.xy,0.,1.);}',
    fragmentShader:'uniform sampler2D previous; varying vec2 coord; void main(){gl_FragColor=texture2D(previous,coord);}',
  })
  const quad=new FullScreenQuad(blend)
  return {
    capture(){
      renderer.getDrawingBufferSize(size)
      if(!image||image.image.width!==size.x||image.image.height!==size.y){
        image?.dispose()
        image=new FramebufferTexture(size.x,size.y)
        blend.uniforms.previous.value=image
      }
      renderer.copyFramebufferToTexture(image)
    },
    overlay(alpha:number){
      blend.blendAlpha=alpha
      renderer.autoClear=false
      quad.render(renderer)
      renderer.autoClear=true
    },
    dispose(){
      image?.dispose()
      blend.dispose()
      quad.dispose()
    },
  }
}

