import {
  Box3, MathUtils, Mesh, PerspectiveCamera, Raycaster, Scene, Vector2, Vector3, WebGLRenderer,
  type Material, type Object3D, type BufferGeometry,
} from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js'
import { parts,partIds, type PartId } from '../data/catalog'
import { finishCar, lightStage, type Finish } from './lighting'
import { Assembly, detailLayout, framing, mainPins, type Motion, type Pose } from './mechanics'
import { makeLinkages } from './linkages'

export type Hooks={
  select:(id:PartId)=>void
  open:(id:Motion)=>void
  pin:(id:PartId,x?:number,y?:number)=>void
  ready:()=>void
  failed:()=>void
}
export type Viewer={
  configure:(pose:Pose,finish:Finish)=>void
  reset:()=>void
  zoom:(scale:number)=>void
  orbit:(turn:number,elevation:number)=>void
  focus:(id:Motion)=>void
  dispose:()=>void
}

const controlTarget=new Vector3(-.15,.884,0)
const defaultDistance=8.84
const pi=Math.PI
const origin=new Vector3()
const getPos=(v:Vector3,g:Assembly)=>v.copy(g.center).applyMatrix4(g.transform)
const partFor=(g:Assembly):PartId|undefined=>{
  if(g.data.part)return g.data.part
  if(['Grille','Front bumper'].includes(g.data.component))return 'radiator'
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

function frameBounds(box:Box3,view:Vector3,groups:Assembly[],fov:number,aspect:number){
  const center=box.getCenter(new Vector3())
  const right=view.clone().cross(new Vector3(0,1,0)).normalize()
  const up=right.clone().cross(view)
  const tangent=Math.tan(MathUtils.degToRad(fov/2))
  // Solve the four perspective frustum inequalities over the individual
  // component boxes so empty corners do not push the camera too far back.
  let l=-Infinity,r=-Infinity,top=-Infinity,bottom=-Infinity
  const point=new Vector3()
  const horizontal=aspect*.912*tangent, vertical=.678*tangent
  for(const g of groups){
    if(!g.visible)continue
    const {min,max}=g.box
    for(const x of [min.x,max.x])for(const y of [min.y,max.y])for(const z of [min.z,max.z]){
      point.set(x,y,z).add(g.target).sub(center)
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
  let finish=appearance
  const assemblies:Assembly[]=[]
  const moving=new Map<Motion,Assembly>()
  const selectable=new Map<PartId,Assembly[]>()
  const raycaster=new Raycaster()
  const ndc=new Vector2()
  const viewGoal=new Vector3(),targetGoal=new Vector3()
  const direction=new Vector3(),tween=new Vector3()
  let moveCamera=false,goalDistance=defaultDistance
  let frame=0,lastFrame=0,movingCanvas=false,idleTimer=0
  let width=1,height=1,scale=1
  let model:Object3D|undefined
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
  function target(center:Vector3,view:Vector3,distance:number,immediate=false){
    controls.minDistance=pose.part||detailView? .108:1.12
    targetGoal.copy(center)
    viewGoal.copy(view).normalize()
    goalDistance=MathUtils.clamp(distance,controls.minDistance,controls.maxDistance)
    moveCamera=!immediate&&!reduced.matches
    if(!moveCamera){
      controls.target.copy(center)
      camera.position.copy(viewGoal).multiplyScalar(goalDistance).add(center)
      controls.update()
    }
    request()
  }
  function fit(immediate=false,keepAngle=false){
    detailView=undefined
    const view=keepAngle?camera.position.clone().sub(controls.target).normalize():framing(pose.part)
    if(pose.exploded&&!pose.part&&!keepAngle)view.set(-.63,.355,.739).normalize()
    if(!pose.exploded&&!pose.part){
      const wide=pose.open.some(id=>['frontL','frontR','rearL','rearR'].includes(id))
      const tall=pose.open.includes('hatch')||pose.open.includes('hood')
      const center=controlTarget.clone()
      if(tall)center.y+=.12
      if(pose.open.includes('hatch'))center.x+=.28
      target(center,view,defaultDistance*(wide?1.205:tall?1.12:1),immediate)
    }else if(!carBounds.isEmpty()){
      const {center,dist}=frameBounds(carBounds,view,assemblies,camera.fov,camera.aspect)
      target(center,view,dist,immediate)
    }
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
      case 'hatch':case 'cargoFloor':target(new Vector3(1.953,.985,0),new Vector3(1,.42,.104),4.29);break
      case 'fuel':target(group.center,new Vector3(.135,.13,-1),1.441);break
      case 'glovebox':target(new Vector3(-.61,.815,-.33),new Vector3(.605,.14,-.64),1.59);break
      case 'console':target(new Vector3(-.113,.751,0),new Vector3(.21,.56,.16),1.31);break
      default:target(new Vector3(back?.681:-.292,.955,.758*side),new Vector3(.38,.207,side),4.663)
    }
  }
  function updateLayout(){
    carBounds=new Box3()
    for(const group of assemblies){
      const offset=pose.part?detailLayout(pose.part,group):pose.exploded?new Vector3(...group.data.explode):origin
      group.visible=!!offset
      if(offset){
        group.target.copy(offset)
        carBounds.union(group.box.clone().translate(offset))
      }
      group.object.visible=group.visible
    }
    if(carBounds.isEmpty()&&pose.part){
      for(const g of selectable.get(pose.part)??[]){
        g.visible=g.object.visible=true
        g.target.set(0,0,0)
        carBounds.union(g.box)
      }
    }
  }
  function resize(){
    const w=canvas.clientWidth,h=canvas.clientHeight
    if(width===w&&height===h)return
    const previous=camera.aspect
    width=w;height=h
    if(!width||!height)return
    camera.aspect=width/height
    // Keep the SUV's width constant through changes in sidebar and window size.
    const fieldHeight=Math.max(2.92,4.63/camera.aspect)
    camera.fov=2*MathUtils.radToDeg(Math.atan(fieldHeight*.5/defaultDistance))
    camera.updateProjectionMatrix()
    scale=Math.max(1,Math.min(2,window.devicePixelRatio*1.28,Math.sqrt(3900000/(width*height))))
    renderer.setPixelRatio(scale)
    renderer.setSize(width,height,false)
    if(started&&Math.abs(previous-camera.aspect)>.02&&!detailView)fit(true,true)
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
    camera.getWorldDirection(direction).negate()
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
      for(const id of [pose.part,...partIds.filter(p=>p!==pose.part)]){
        const list=selectable.get(id)
        if(!list||pinned.size>=5)continue
        const g=list.find(a=>a.visible&&a.data.component.startsWith('Outer pad'))??
          list.find(a=>a.visible&&!a.data.component.startsWith('Lug '))??list.find(a=>a.visible)
        if(g)place(id,getPos(pinPosition,g))
      }
      return
    }
    for(const id of mainPins){
      let at:Vector3|undefined
      if(pose.exploded){
        const groups=selectable.get(id)??[]
        const near=groups.find(g=>g.visible&&g.data.component.endsWith(side>0?' L':' R'))??
          groups.find(g=>g.visible&&g.data.component.endsWith(side>0?'FL':'FR'))??groups[0]
        if(near)at=getPos(pinPosition,near)
      }else{
        switch(id){
          case 'oil':if(direction.x<.22)at=pinPosition.set(-1.61,1.098,side*.165);break
          case 'headlights':if(!rear)at=pinPosition.set(-2.038,.883,side*.681);break
          case 'tailLights':if(rear)at=pinPosition.set(2.066,.989,side*.826);break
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
    for(const g of assemblies){
      if(!g.visible)continue
      if(g.data.motion){
        g.angle=slide(g.angle,pose.open.includes(g.data.motion)&&!pose.part&&!pose.exploded?1:0)
        g.articulation(g.angle)
      }
      if(g.offset.distanceToSquared(g.target)>.00000025&&k<1){
        g.offset.lerp(g.target,k)
        again=true
      }else g.offset.copy(g.target)
    }
    for(const g of assemblies){
      if(g.visible)g.position(g.data.mount?moving.get(g.data.mount):undefined)
    }
    spread=slide(spread,pose.exploded&&!pose.part?1:0)
    ground=slide(ground,pose.part?0:1)
    lights?.shadows(spread,ground)
    links?.update(!pose.exploded&&!pose.part)
    if(moveCamera){
      const dist=camera.position.distanceTo(controls.target)
      direction.copy(camera.position).sub(controls.target).normalize()
      // A half-turn has no unique shortest path. Pick a side and avoid
      // crossing through the cabin on opposing camera transitions.
      if(direction.dot(viewGoal)<-.92)direction.applyAxisAngle(tween.set(0,1,0),.5*k)
      direction.lerp(viewGoal,k).normalize()
      controls.target.lerp(targetGoal,k)
      camera.position.copy(direction).multiplyScalar(MathUtils.lerp(dist,goalDistance,k)).add(controls.target)
      if(Math.abs(dist-goalDistance)<.001&&controls.target.distanceToSquared(targetGoal)<1e-6&&direction.distanceToSquared(viewGoal)<1e-6){
        controls.target.copy(targetGoal)
        camera.position.copy(viewGoal).multiplyScalar(goalDistance).add(targetGoal)
        moveCamera=false
      }else again=true
    }
    if(controls.update())again=true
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
    renderer.render(scene,camera)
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
      if(!group.visible||!raycaster.ray.intersectsBox(rect.copy(group.box).applyMatrix4(group.transform)))continue
      const result=raycaster.intersectObject(group.object,true)[0]
      if(!result||result.distance>=distance)continue
      distance=result.distance
      best=group
    }
    return best
  }
  let pick:{x:number,y:number,id:number}|undefined
  const start=()=>{moveCamera=false;inside=true;request()}
  const end=()=>{inside=false;request()}
  const down=(e:PointerEvent)=>{
    if(e.button!==0||!e.isPrimary){pick=undefined;return}
    pick={x:e.clientX,y:e.clientY,id:e.pointerId}
  }
  const move=(e:PointerEvent)=>{
    if(pick&&Math.hypot(e.clientX-pick.x,e.clientY-pick.y)>5)pick=undefined
  }
  const up=(e:PointerEvent)=>{
    move(e)
    if(!started||pick?.id!==e.pointerId)return
    pick=undefined
    const g=hit(e)
    if(!g)return
    const part=partFor(g)
    const motion=g.data.motion
    if(motion&&!pose.exploded&&!pose.part)hooks.open(motion)
    else if(part&&part in parts)hooks.select(part)
    else if(motion)hooks.open(motion)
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

  async function load(){
    const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
    const [car,stage]=await Promise.all([
      loader.loadAsync('/model/forester.glb'),lightStage(renderer,scene),
    ])
    if(disposed){release(car.scene);stage.dispose();return}
    model=car.scene
    lights=stage
    scene.add(model)
    applyStyle=finishCar(model,stage.panorama,finish)
    model.updateMatrixWorld(true)
    model.traverse(object=>{
      if(!object.userData.component)return
      const a=new Assembly(object)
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
    updateLayout()
    fit(true)
    if(queuedFocus)focus(queuedFocus)
    request()
  }
  void load().catch(error=>{if(!disposed){console.error(error);hooks.failed()}})
  return {
    configure(next,settings){
      const refit=next.exploded!==pose.exploded||next.part!==pose.part
      const reframe=!!next.open.length!==!!pose.open.length
      const closing=detailView&&!next.open.includes(detailView)
      pose=next
      if(settings!==finish)applyStyle?.(settings)
      finish=settings
      if(!model)return
      if(refit)updateLayout()
      if(refit||closing)fit()
      else if(reframe&&!detailView)fit(false,true)
      request()
    },
    zoom(factor){
      const distance=moveCamera?goalDistance:camera.position.distanceTo(controls.target)
      if(!moveCamera){
        targetGoal.copy(controls.target)
        viewGoal.copy(camera.position).sub(controls.target).normalize()
      }
      target(targetGoal,viewGoal,distance*factor)
    },
    orbit(turn,elevation){
      const v=camera.position.clone().sub(controls.target)
      v.applyAxisAngle(new Vector3(0,1,0),turn)
      v.applyAxisAngle(new Vector3(0,1,0).cross(v).normalize(),elevation)
      target(controls.target,v,v.length())
    },
    focus,
    reset:()=>fit(),
    dispose(){
      disposed=true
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
      lights?.dispose()
      links?.dispose()
      renderer.dispose()
    },
  }
}

