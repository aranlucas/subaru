import {
  Box3, MathUtils, Matrix4, Mesh, PerspectiveCamera, Raycaster, Scene, Vector2, Vector3, WebGLRenderer,
  type Material, type Object3D, type BufferGeometry,
} from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js'
import { parts,partIds, type PartId } from '../data/catalog'
import { finishCar, lightStage } from './lighting'
import type { Finish } from '../data/finish'
import { Assembly, cornerFor, detailLayout, framing, inPhoto, photoNear, projectLens, seatPosition, wheelPosition, mainPins, steerFront, type Motion, type Pose, type Corner } from './mechanics'
import { overviewOffset, focusPiece, releaseWheel } from './explosion'
import { compositor, duration, ease, flight, lane, sequence, travel, visibility, type Cut, type Shot } from './transition'
import { createCallouts,tailLens } from './callouts'
import { makeLinkages } from './linkages'
import { modelFile } from './modelFile'

export type Hooks={
  callouts:HTMLDivElement
  inspect:(name:string|undefined)=>void
  select:(id:PartId)=>void
  open:(id:Motion)=>void
  pin:(id:PartId,x?:number,y?:number)=>void
  ready:()=>void
  failed:(reload?:boolean)=>void
}
export type Viewer={
  configure:(pose:Pose,finish:Finish)=>void
  reset:()=>void
  zoom:(scale:number)=>void
  orbit:(turn:number,elevation:number)=>void
  focus:(id:Motion)=>void
  inspect:(part:PartId)=>void
  piece:(component?:string)=>void
  dispose:()=>void
}

const controlTarget=new Vector3(-.15,.884,0)
const defaultDistance=8.84
const pi=Math.PI
const origin=new Vector3()
const identity=new Matrix4()
const getPos=(v:Vector3,g:Assembly)=>v.copy(g.center).applyMatrix4(g.transform)
const partFor=(g:Assembly):PartId|undefined=>{
  if(g.data.part)return g.data.part
  if(g.data.component==='Windshield')return 'wipers'
}
const release=(root:Object3D)=>{
  const materials=new Set<Material>()
  const geometries=new Set<BufferGeometry>()
  root.traverse(o=>{
    if(o instanceof Mesh){
      geometries.add(o.geometry)
      if(Array.isArray(o.material))o.material.forEach(m=>materials.add(m))
      else materials.add(o.material)
    }
  })
  for(const mesh of geometries)mesh.dispose()
  for(const m of materials)m.dispose()
}

function frameBounds(box:Box3,view:Vector3,groups:Assembly[],fov:number,aspect:number,rest=false,panels?:Map<Assembly,Matrix4>){
  const center=box.getCenter(new Vector3())
  const right=view.clone().cross(new Vector3(0,1,0)).normalize()
  const up=right.clone().cross(view)
  const tangent=Math.tan(MathUtils.degToRad(fov/2))
  // Solve the four perspective frustum inequalities over the individual
  // component boxes so empty corners do not push the camera too far back.
  let l=-Infinity,r=-Infinity,top=-Infinity,bottom=-Infinity
  const point=new Vector3()
  const horizontal=aspect*.912*tangent, vertical=(panels?.size ? .773 : .678)*tangent
  for(const g of groups){
    if(!g.visible&&!rest)continue
    const {min,max}=g.box
    const transform=panels?.get(g)
    for(const x of [min.x,max.x])for(const y of [min.y,max.y])for(const z of [min.z,max.z]){
      point.set(x,y,z)
      if(transform)point.applyMatrix4(transform)
      point.add(rest?origin:g.target).sub(center)
      const depth=point.dot(view)
      const px=point.dot(right),py=point.dot(up)
      l=Math.max(l,-px+horizontal*depth)
      r=Math.max(r,px+horizontal*depth)
      bottom=Math.max(bottom,-py+vertical*depth)
      top=Math.max(top,py+vertical*depth)
    }
  }
  const dist=Math.max(.19,(l+r)/(2*horizontal),(top+bottom)/(2*vertical))
  center.addScaledVector(right,(r-l)/2)
  center.addScaledVector(up,(top-bottom)/2+.051*tangent*dist)
  return {center,dist}
}

type Stage=Awaited<ReturnType<typeof lightStage>>
export function createViewer(canvas:HTMLCanvasElement,initial:Pose,appearance:Finish,hooks:Hooks): Viewer{
  const renderer=new WebGLRenderer({canvas,antialias:true,alpha:true,powerPreference:'high-performance'})
  const scene=new Scene()
  const camera=new PerspectiveCamera(23,1,.018,120)
  const controls=new OrbitControls(camera,canvas)
  controls.enableDamping=true
  controls.dampingFactor=.16
  controls.minDistance=.13
  controls.maxDistance=26
  controls.minPolarAngle=.07
  controls.maxPolarAngle=pi*.765
  controls.zoomSpeed=1.05
  controls.rotateSpeed=.64
  controls.panSpeed=.63
  controls.target.copy(controlTarget)
  camera.position.copy(framing(null)).multiplyScalar(defaultDistance).add(controlTarget)
  controls.update()
  let pose=initial
  let steering=steerFront(initial.photo)
  let finish=appearance
  const assemblies:Assembly[]=[]
  const moving=new Map<Motion,Assembly>()
  const selectable=new Map<PartId,Assembly[]>()
  const raycaster=new Raycaster()
  const ndc=new Vector2()
  const direction=new Vector3()
  const composite=compositor(renderer)
  let corner:Corner='FL'
  let selectedSource:string|undefined
  let overview:Shot|undefined
  let homeAngle:Shot|undefined
  let track:{sample:ReturnType<typeof flight>,start:number,duration:number,end:Shot}|undefined
  let motion:{kind:Cut,start:number,duration:number,previous:Pose,blend:boolean}|undefined
  let progress=1
  let crossfade=1
  const currentShot=():Shot=>({
    center:controls.target.clone(), view:camera.position.clone().sub(controls.target).normalize(),
    distance:camera.position.distanceTo(controls.target),
  })
  let frame=0,lastFrame=0,movingCanvas=false,idleTimer=0
  let width=1,height=1,scale=1
  let model:Object3D|undefined
  let tire:Assembly|undefined
  let lights:Stage|undefined
  let links:ReturnType<typeof makeLinkages>|undefined
  let applyStyle:ReturnType<typeof finishCar>|undefined
  let carBounds=new Box3()
  let disposed=false,started=false,inside=false
  let spread=0,ground=1
  let detailView:Motion|undefined
  let queuedFocus:Motion|undefined
  const reduced=window.matchMedia('(prefers-reduced-motion: reduce)')
  const request=()=>{
    if(!frame&&!disposed&&model&&width>1&&height>1)frame=requestAnimationFrame(render)
  }
  function setShot(end:Shot,immediate=false,kind:Cut='focus',via?:Shot,ms=640){
    controls.minDistance=pose.part||detailView?.length? .08:1.12
    end.distance=MathUtils.clamp(end.distance,controls.minDistance,controls.maxDistance)
    end.view.normalize()
    track=undefined
    if(immediate||reduced.matches||!started){
      controls.target.copy(end.center)
      camera.position.copy(end.view).multiplyScalar(end.distance).add(end.center)
      controls.update()
    }else{
      track={start:performance.now(),sample:flight(currentShot(),end,kind,via),duration:ms,end}
    }
    request()
  }
  function target(center:Vector3,view:Vector3,distance:number,immediate=false,ms=660){
    setShot({center:center.clone(),view:view.clone(),distance},immediate,'focus',undefined,ms)
  }
  function lookAtPart(id:PartId,assembled:boolean){
    const system=parts[id].system
    const dir=framing(id)
    if(assembled){
      if(system==='wheels'||system==='brakes'||system==='suspension')dir.set(-.389,.195,1)
      if(id==='headlights')dir.set(-.962,.179,.59)
    }
    if(['wheels','brakes','suspension'].includes(system)||id==='headlights'||id==='tailLights'){
      dir.z*=corner[1]==='R'?-1:1
    }
    return dir.normalize()
  }
  function frameOverview(view:Vector3){
    if(!pose.open.length||carBounds.isEmpty())return {center:controlTarget.clone(),view,distance:defaultDistance}
    // Project the final pose, including attached windows and gate lamps.
    // Measuring into fresh matrices leaves the in-flight opening untouched.
    const panels=new Map<Assembly,Matrix4>()
    for(const g of assemblies){
      if(!g.visible)continue
      const {motion,mount}=g.data
      const transform=motion&&pose.open.includes(motion)?g.articulation(1,new Matrix4()):undefined
      const parent=mount&&pose.open.includes(mount)?moving.get(mount):undefined
      if(parent)panels.set(g,parent.articulation(1,new Matrix4()).multiply(transform??new Matrix4()))
      else if(transform)panels.set(g,transform)
    }
    const {center,dist}=frameBounds(carBounds,view,assemblies,camera.fov,camera.aspect,false,panels)
    return {center,view,distance:dist}
  }
  function shot(keepAngle=false):Shot{
    const view=keepAngle?currentShot().view:
      pose.part?lookAtPart(pose.part,!pose.exploded):framing(null)
    if(!pose.exploded&&!pose.part||carBounds.isEmpty())return frameOverview(view)
    if(pose.exploded&&!pose.part&&!keepAngle)view.set(-.71,.535,.842).normalize()
    const {center,dist}=frameBounds(carBounds,view,assemblies,camera.fov,camera.aspect)
    return {center,view,distance:dist}
  }
  function fit(immediate=false,keepAngle=false){
    detailView=undefined
    setShot(shot(keepAngle),immediate)
  }
  let solo:Assembly|undefined
  function piece(component?:string){
    const g=component?assemblies.find(a=>a.visible&&a.data.component===component):undefined
    solo=g
    hooks.inspect(g?.data.component)
    if(!g){fit();return}
    const view=currentShot().view
    const {center,dist}=frameBounds(g.box.clone().translate(g.target),view,[g],camera.fov,camera.aspect)
    target(center,view,dist*1.08,false,500)
  }
  const labels=createCallouts(hooks.callouts,g=>{
    if(pose.part){piece(g.data.component);return}
    if(!g.data.part)return
    selectedSource=g.data.component
    hooks.select(g.data.part)
  })
  function inspect(part:PartId){
    const group=focusPiece(part,assemblies)
    if(!group)return
    const center=getPos(new Vector3(),group)
    const view=currentShot().view
    const size=group.box.getSize(new Vector3()).length()
    const maxHeight=2*Math.tan(camera.fov*Math.PI/360)
    const distance=Math.max(.3,size/Math.min(.72*maxHeight,.83*maxHeight*camera.aspect))
    target(center,view,Math.min(distance,Math.max(.55,currentShot().distance*.72)))
  }
  function focus(id:Motion){
    if(!model){queuedFocus=id;return}
    const group=moving.get(id)
    if(!group)return
    detailView=id
    const side=id.endsWith('L')?1:-1
    const back=id.toLowerCase().includes('rear')||id.startsWith('windowR')
    switch(id){
      case 'hood':target(new Vector3(-1.57,.992,0),new Vector3(-.92,.97,.25),4.72);break
      case 'seatL':case 'seatR':target(new Vector3(.89,.945,.3*side),new Vector3(.33,.42,side),3.91);break
      case 'fuseLid':target(new Vector3(-1.56,.961,.566),new Vector3(-.48,1,.32),2.23);break
      case 'airbox':target(new Vector3(-1.61,.9,-.455),new Vector3(-.37,1,-.69),2.49);break
      case 'hatch':target(new Vector3(1.946,1.115,0),new Vector3(1,.3,.24),5.38);break
      case 'cargoFloor':target(new Vector3(1.96,.903,0),new Vector3(1,.464,.104),4.21);break
      case 'fuel':target(group.center,new Vector3(.135,.13,-1),1.441);break
      case 'glovebox':target(new Vector3(-.61,.815,-.33),new Vector3(.605,.14,-.64),1.59);break
      case 'console':target(new Vector3(.112,.81,0),new Vector3(-.47,.67,.58),1.12);break
      default:target(new Vector3(back?.681:-.292,.955,.758*side),new Vector3(.38,.207,side),4.663)
    }
  }
  function updateLayout(){
    carBounds=new Box3()
    for(const group of assemblies){
      // In the overview each subassembly has a single path and clock.
      group.order=lane(group,!pose.part)
      const hiddenRail=group.data.component.startsWith('Roof rail')&&!finish.rails
      const useAlloy=finish.wheelDesign==='Alloy'
      const hiddenWheel=useAlloy?/^(Steel wheel |Wheel cover )/.test(group.data.component):group.data.component.startsWith('Rim ')
      const offset=hiddenRail||hiddenWheel||!inPhoto(group.data.component,pose.photo)?null:pose.part?detailLayout(pose.part,group,corner):pose.exploded?overviewOffset(group):origin
      if(!group.data.motion){
        const name=group.data.component
        group.rotation.copy(seatPosition(name,pose.photo)??wheelPosition(name,pose.photo)??identity)
      }
      group.visible=!!offset
      if(offset){
        group.target.copy(offset).multiplyScalar(pose.exploded?pose.amount:0)
        carBounds.union(group.box.clone().translate(group.target))
      }else group.target.set(0,0,0)
    }
    if(carBounds.isEmpty()&&pose.part){
      for(const g of selectable.get(pose.part)??[]){
        g.visible=true
        carBounds.union(g.box)
      }
    }
  }
  function closeup(part:PartId,kind:Cut,from:Shot,goal:Shot,wholeExploded:boolean){
    const entering=kind==='enter'
    const members=assemblies.filter(g=>entering?g.visible:g.previouslyVisible)
    const box=new Box3()
    for(const g of members)box.union(g.box)
    if(!members.length||wholeExploded)return
    const view=lookAtPart(part,true)
    // Begin with the assembled hardware, then give the camera room to
    // ease back as the fasteners and surrounding pieces fan out.
    const {center,dist}=frameBounds(box,view,members,camera.fov,camera.aspect,true)
    const main=members.find(g=>g.data.part===part)
    if(main)center.lerp(main.center,.16)
    const overview=entering?from:goal
    const detail=entering?goal:from
    const distance=Math.min(overview.distance*.826,Math.max(.57,dist*.86,detail.distance*.59))
    return {center,view,distance}
  }
  function relocate(previous:Pose,scrub=false){
    if(solo){solo=undefined;hooks.inspect(undefined)}
    const kind=sequence(previous,pose)
    const start=currentShot()
    const prior=motion&&crossfade<.5?motion.previous:previous
    for(const g of assemblies){
      g.previouslyVisible=motion&&crossfade<.5?g.previouslyVisible:g.visible
      g.start.copy(g.offset)
    }
    if(!previous.part&&pose.part)overview=start
    if(!previous.part&&!previous.exploded&&!pose.part&&pose.exploded)homeAngle=start
    if(pose.part){
      const side:Corner=start.view.z<0?'FR':'FL'
      corner=cornerFor(pose.part,previous.part?corner:side,selectedSource??(!previous.part&&pose.part==='tires'?'Tire R'+side[1]:undefined))
    }
    selectedSource=undefined
    detailView=undefined
    updateLayout()
    let end=shot(scrub)
    if(!scrub&&kind==='exit'&&overview)end=overview
    if(!scrub&&kind==='assemble'&&!pose.part&&homeAngle)end=homeAngle
    if(!scrub&&kind==='explode'&&!pose.part){
      end.view.copy(start.view)
      end.view.y=Math.max(.395,Math.min(.82,end.view.y+.32))
      end.view.normalize()
      const bounds=frameBounds(carBounds,end.view,assemblies,camera.fov,camera.aspect)
      end={view:end.view,center:bounds.center,distance:bounds.dist}
    }
    const part=pose.part||previous.part
    const via=part&&(kind==='enter'||kind==='exit')?
      closeup(part,kind,start,end,kind==='enter'?previous.exploded:pose.exploded):undefined
    const immediate=scrub||reduced.matches||!started||!width||!height
    const ms=duration(kind,!!pose.part)
    let blend=false
    for(const g of assemblies){
      if(g.previouslyVisible!==g.visible)blend=true
      if(!g.previouslyVisible&&g.visible)g.start.copy(kind==='exit'&&pose.exploded?g.target:origin)
    }
    progress=crossfade=immediate?1:0
    motion=immediate?undefined:{kind,previous:prior,start:performance.now(),duration:ms,blend}
    if(scrub&&pose.amount<=1&&previous.amount<=1){
      end.distance=Math.max(end.distance,start.distance)
    }
    if(kind==='switch'&&!blend&&pose.part&&pose.exploded){
      const anchor=focusPiece(pose.part,assemblies)
      if(anchor){
        const at=anchor.center.clone().add(anchor.target)
        end.center.lerp(at,.39)
        end.distance*=.86
      }
    }
    setShot(end,immediate,kind,via,ms)
    canvas.dataset.transition=motion?kind:'idle'
  }
  function lens(){
    const aspect=width&&height?width/height:camera.aspect
    const fieldHeight=Math.max(2.92,4.63/aspect)
    camera.near=photoNear(pose.photo)
    camera.fov=pose.photo?.fov??2*MathUtils.radToDeg(Math.atan(fieldHeight*.5/defaultDistance))
    projectLens(camera,aspect,pose.photo)
    controls.enabled=!pose.photo
    if(pose.photo){
      track=undefined
      camera.position.fromArray(pose.photo.eye)
      controls.target.fromArray(pose.photo.target)
      camera.lookAt(controls.target)
      if(pose.photo.roll)camera.rotateZ(pose.photo.roll)
    }
  }
  function resize(){
    const w=canvas.clientWidth,h=canvas.clientHeight
    if(width===w&&height===h)return
    const previous=camera.aspect
    width=w;height=h
    if(!width||!height)return
    // Keep the SUV's width constant through changes in sidebar and window size.
    lens()
    scale=Math.max(1,Math.min(2,window.devicePixelRatio*1.28,Math.sqrt(3900000/(width*height))))
    renderer.setPixelRatio(scale)
    renderer.setSize(width,height,false)
    if(started&&Math.abs(previous-camera.aspect)>.02&&!detailView&&!pose.photo&&!solo)fit(true,true)
    request()
  }
  const ro=new ResizeObserver(resize)
  ro.observe(canvas)
  resize()
  const pinPosition=new Vector3()
  const placed:Vector2[]=[]
  const pinned=new Set<PartId>()
  function pins(){
    for(const id of pinned)hooks.pin(id)
    pinned.clear()
    if(solo||!pose.pins||motion&&progress<.825){labels.hide();return}
    camera.getWorldDirection(direction).negate()
    if(pose.exploded&&pose.amount>.033&&labels.project(assemblies,pose.part,corner,direction,camera,width,height))return
    labels.hide()
    if(pose.exploded&&pose.amount<=.033)return
    const side=direction.z<0?-1:1
    const rear=direction.x>.06
    const pad=width<570?22:41
    placed.length=0
    const place=(id:PartId,location?:Vector3)=>{
      if(!pose.pins||!location||detailView||pose.open.length){
        hooks.pin(id);return
      }
      location.project(camera)
      const x=(location.x*.5+.5)*width
      const y=(.5-.5*location.y)*height
      if(Math.abs(location.z)>1||x<pad*.6||x>width-pad*.6||y<(width<610?86:128)||y>height-(width<610?64:86)||
        placed.some(p=>Math.hypot(p.x-x,p.y-y)<pad+3)){
        hooks.pin(id);return
      }
      placed.push(new Vector2(x,y))
      pinned.add(id)
      hooks.pin(id,x,y)
    }
    if(pose.part){
      // An assembled lamp has no other selectable part. Keep its glass
      // unobstructed. Clicking it or using Zoom still moves in closer.
      if(pose.part==='headlights'||pose.part==='tailLights')return
      for(const id of [pose.part,...partIds.filter(p=>p!==pose.part)]){
        if(pinned.size>=6)break
        const g=focusPiece(id,assemblies)
        if(g)place(id,getPos(pinPosition,g))
      }
      return
    }
    for(const id of mainPins){
      let at:Vector3|undefined
      if(pose.exploded){
        const groups=selectable.get(id)??[]
        const hand=side>0?'L':'R'
        const target=(id==='tires'?'R':'F')+hand
        const near=groups.find(g=>g.visible&&g.data.component.endsWith(target)&&g.data.component.startsWith('Outer pad'))??
          groups.find(g=>g.visible&&g.data.component.endsWith(target))??
          groups.find(g=>g.visible&&g.data.component.endsWith(' '+hand))??focusPiece(id,groups)
        if(near)at=getPos(pinPosition,near)
      }else{
        switch(id){
          case 'oil':if(direction.x<.22)at=pinPosition.set(-1.61,1.098,side*.165);break
          case 'headlights':if(!rear)at=pinPosition.set(-2.038,.883,side*.681);break
          case 'tailLights':if(rear)at=pinPosition.set(tailLens[0],tailLens[1],side*tailLens[2]);break
          case 'frontPads':if(Math.abs(direction.z)>.36)at=pinPosition.set(-1.3475,.361,side*.902);break
          case 'cvt':if(Math.abs(direction.z)>.32)at=pinPosition.set(.159,.543,side*.89);break
          case 'tires':if(Math.abs(direction.z)>.28)at=pinPosition.set(1.3225,.353,side*.908);break
        }
      }
      place(id,at)
    }
  }

  function render(now:number){
    frame=0
    if(disposed||!model||!width||!height)return
    const dt=MathUtils.clamp((now-lastFrame)/1000,.008,.09)
    lastFrame=now
    const k=reduced.matches||!started?1:1-Math.exp(-9.75*dt)
    let again=false
    const slide=(a:number,b:number)=>{
      if(Math.abs(a-b)<.001||k===1)return b
      again=true
      return MathUtils.lerp(a,b,k)
    }
    const change=motion
    if(change){
      progress=reduced.matches?1:MathUtils.clamp((now-change.start)/change.duration,0,1)
      crossfade=change.blend?visibility(change.kind,progress):1
      if(progress<1)again=true
      else{motion=undefined;canvas.dataset.transition='idle'}
    }
    const layer=change?.kind
    const returning=layer==='exit'
    const selected=pose.part??change?.previous.part
    const whole=returning?pose:change?.previous
    const approach=returning?1-progress:progress
    const uncover=selected&&(layer==='enter'||returning)&&!whole?.exploded
    const underHood=uncover&&(['engine','cooling'].includes(parts[selected].system)&&selected!=='fuelFilter'||
      ['airFilter','fuses','battery','alternator','brakeFluid','washer'].includes(selected))
    const behindWheel=uncover&&['brakes','suspension'].includes(parts[selected].system)&&selected!=='brakeFluid'
    for(const g of assemblies){
      if(!g.visible&&!(g.previouslyVisible&&crossfade<1)){
        g.object.visible=false
        if(g.data.motion){g.angle=0;g.rotation.identity()}
        continue
      }
      if(g.data.motion){
        const id=g.data.motion
        const open=pose.open.includes(id)&&!pose.part&&!pose.exploded
        if(pose.photo)g.angle=open?1:0
        else if(id==='hood'&&underHood){
          const initial=whole?.open.includes('hood')?1:0
          g.angle=MathUtils.lerp(initial,.92,ease(approach,.012,.538))
        }else g.angle=slide(g.angle,open?1:0)
        g.articulation(g.angle)
      }
      if(change){
        const offset=travel(change.kind,progress,g.order,g.data.component)
        g.offset.lerpVectors(g.start,g.target,offset)
        if(behindWheel)releaseWheel(g,corner,ease(approach,.071,.558))
      }else g.offset.copy(g.target)
    }
    for(const g of assemblies){
      if(g.data.pressWith)g.press(moving.get(g.data.pressWith)?.angle??0)
      if(g.visible||g.previouslyVisible&&crossfade<1)g.position(g.data.mount?moving.get(g.data.mount):undefined,steering)
    }
    spread=pose.part?0:Math.abs(tire?.offset.z??0)
    ground=change&&change.blend?MathUtils.lerp(change.previous.part?0:1,pose.part?0:1,crossfade):pose.part?0:1
    lights?.shadows(spread,ground,moving.get('hatch')?.angle??0)
    links?.update(!pose.exploded&&!pose.part||!!change&&!change.previous.exploded&&!change.previous.part&&crossfade<.86)
    if(track){
      const at=reduced.matches?1:MathUtils.clamp((now-track.start)/track.duration,0,1)
      track.sample(at,controls.target,camera.position)
      if(at>=1)track=undefined
      else again=true
    }
    if(pose.photo)lens()
    else if(controls.update())again=true
    if(again||inside){
      if(!movingCanvas&&started){
        movingCanvas=true
        renderer.setPixelRatio(Math.min(scale,Math.max(.78,Math.sqrt(1200000/(width*height)))))
      }
      window.clearTimeout(idleTimer)
      idleTimer=window.setTimeout(()=>{
        if(disposed||inside)return
        movingCanvas=false
        renderer.setPixelRatio(scale)
        request()
      },180)
    }
    // The outgoing and incoming subsets share a moving camera and every
    // shared part has one world matrix, even at the midpoint of the blend.
    if(crossfade<1){
      for(const g of assemblies)g.object.visible=g.previouslyVisible
      if(links)links.root.visible=!!change&&!change.previous.part&&!change.previous.exploded
      renderer.render(scene,camera)
      if(crossfade>0)composite.capture()
    }
    if(crossfade>0){
      for(const g of assemblies)g.object.visible=g.visible&&(!solo||g===solo)
      if(links)links.root.visible=!pose.part&&!pose.exploded
      renderer.render(scene,camera)
      if(crossfade<1)composite.overlay(1-crossfade)
    }
    pins()
    if(!started){started=true;hooks.ready()}
    if(again)request()
  }
  const rect=new Box3()
  function hit(event:PointerEvent){
    const bounds=canvas.getBoundingClientRect()
    ndc.set((event.clientX-bounds.left)*2/width-1,1-(event.clientY-bounds.top)*2/height)
    raycaster.setFromCamera(ndc,camera)
    let best:Assembly|undefined
    let distance=Infinity
    for(const group of assemblies){
      if(!group.visible||solo&&group!==solo||!raycaster.ray.intersectsBox(rect.copy(group.box).applyMatrix4(group.transform)))continue
      const result=raycaster.intersectObject(group.object,true)[0]
      if(!result||result.distance>=distance)continue
      distance=result.distance
      best=group
    }
    return best
  }
  let pick:{x:number,y:number,id:number}|undefined
  const start=()=>{track=undefined;inside=true;request()}
  const end=()=>{inside=false;request()}
  const down=(e:PointerEvent)=>{
    if(pose.photo||e.button!==0||!e.isPrimary){pick=undefined;return}
    pick={x:e.clientX,y:e.clientY,id:e.pointerId}
  }
  const move=(e:PointerEvent)=>{
    if(pick&&Math.hypot(e.clientX-pick.x,e.clientY-pick.y)>5)pick=undefined
  }
  const up=(e:PointerEvent)=>{
    move(e)
    if(!started||pick?.id!==e.pointerId||motion&&progress<.65)return
    pick=undefined
    const g=hit(e)
    if(!g)return
    const part=partFor(g)
    const panel=g.data.motion
    if(panel&&!pose.exploded&&!pose.part)hooks.open(panel)
    else if(part&&part in parts){
      if(pose.part===part){
        if((parts[part].system==='body'||part==='tailLights'||part==='headlights')&&pose.exploded){piece(solo?undefined:g.data.component);return}
        target(getPos(new Vector3(),g),currentShot().view,Math.max(.185,currentShot().distance*.66))
      }else{
        selectedSource=g.data.component
        hooks.select(part)
      }
    }
    else if(panel)hooks.open(panel)
  }
  const lost=(ev:Event)=>{ev.preventDefault();if(!disposed)hooks.failed()}
  const restored=()=>{started=false;request()}
  canvas.addEventListener('webglcontextlost',lost)
  canvas.addEventListener('webglcontextrestored',restored)
  canvas.addEventListener('pointerdown',down)
  canvas.addEventListener('pointermove',move)
  canvas.addEventListener('pointerup',up)
  controls.addEventListener('start',start)
  controls.addEventListener('end',end)
  controls.addEventListener('change',request)

  const download=new AbortController()
  async function load(){
    const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
    const url='/model/forester.glb?v='+import.meta.env.VITE_FORESTER_ASSET
    // Local Blender exports can change while the dev server stays open.
    const integrity=import.meta.env.PROD?import.meta.env.VITE_FORESTER_INTEGRITY:''
    const [vehicle,environment]=await Promise.allSettled([
      modelFile(url,integrity,download.signal).then(bytes=>loader.parseAsync(bytes,'/model/')),
      lightStage(renderer,scene),
    ])
    if(disposed||vehicle.status==='rejected'||environment.status==='rejected'){
      if(vehicle.status==='fulfilled')release(vehicle.value.scene)
      if(environment.status==='fulfilled')environment.value.dispose()
      if(!disposed){
        for(const result of [vehicle,environment])if(result.status==='rejected')console.error(result.reason)
        hooks.failed(vehicle.status==='rejected'&&import.meta.env.PROD)
      }
      return
    }
    const car=vehicle.value,stage=environment.value
    model=car.scene
    lights=stage
    lights.studio(!!pose.photo,pose.photo?.group==='Interior'&&pose.photo.id!=='cargo')
    scene.add(model)
    applyStyle=finishCar(model,stage.panorama,finish)
    model.updateMatrixWorld(true)
    model.traverse(object=>{
      if(!object.userData.component)return
      const a=new Assembly(object)
      if(a.data.component==='Tire FL')tire=a
      assemblies.push(a)
      if(a.data.motion)moving.set(a.data.motion,a)
      if(a.data.part){
        const list=selectable.get(a.data.part)??[]
        list.push(a)
        selectable.set(a.data.part,list)
      }
    })
    links=makeLinkages(moving)
    scene.add(links.root)
    if(pose.part)corner=cornerFor(pose.part,corner)
    canvas.dataset.transition='idle'
    updateLayout()
    fit(true)
    if(queuedFocus)focus(queuedFocus)
    request()
  }
  void load().catch(error=>{if(!disposed){console.error(error);hooks.failed()}})
  return {
    configure(next,settings){
      const previous=pose
      const refit=next.exploded!==pose.exploded||next.part!==pose.part||!!settings.rails!==!!finish.rails||settings.wheelDesign!==finish.wheelDesign
      const scrub=next.exploded&&!refit&&pose.amount!==next.amount
      const reframe=next.open.length!==pose.open.length
      const openingAll=reframe&&next.open.length===moving.size&&moving.size>0
      const closing=detailView&&!next.open.includes(detailView)
      pose=next
      if(previous.photo!==next.photo){steering=steerFront(next.photo);lens();lights?.studio(!!next.photo,next.photo?.group==='Interior'&&next.photo.id!=='cargo')}
      if(settings!==finish)applyStyle?.(settings)
      finish=settings
      if(!model)return
      if(previous.photo!==next.photo){
        motion=track=undefined
        progress=crossfade=1
        detailView=solo=undefined
        canvas.dataset.transition='idle'
        updateLayout()
        if(!next.photo)fit(true)
      }
      else if(refit||scrub)relocate(previous,scrub)
      else if(closing||openingAll)fit()
      else if(reframe&&!detailView)fit(false,true)
      request()
    },
    zoom(factor){
      const shot=track?.end??currentShot()
      target(shot.center,shot.view,shot.distance*factor,false,280)
    },
    inspect,
    orbit(turn,elevation){
      const v=camera.position.clone().sub(controls.target)
      v.applyAxisAngle(new Vector3(0,1,0),turn)
      v.applyAxisAngle(new Vector3(0,1,0).cross(v).normalize(),elevation)
      target(controls.target,v,v.length(),false,268)
    },
    focus,
    piece,
    reset:()=>{if(solo)piece();else fit()},
    dispose(){
      disposed=true
      download.abort()
      cancelAnimationFrame(frame)
      window.clearTimeout(idleTimer)
      ro.disconnect()
      controls.removeEventListener('start',start)
      controls.removeEventListener('end',end)
      controls.removeEventListener('change',request)
      controls.dispose()
      canvas.removeEventListener('pointerdown',down)
      canvas.removeEventListener('pointermove',move)
      canvas.removeEventListener('pointerup',up)
      canvas.removeEventListener('webglcontextlost',lost)
      canvas.removeEventListener('webglcontextrestored',restored)
      if(model)release(model)
      composite.dispose()
      lights?.dispose()
      labels.dispose()
      links?.dispose()
      renderer.dispose()
    },
  }
}
