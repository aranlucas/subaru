import { Box3, MathUtils, Matrix4, Mesh, Object3D, type PerspectiveCamera, Vector3 } from 'three'
import studioPoses from './studioPoses.json'
import type {Reference} from './reference'
import { parts, type PartId, type System } from '../data/catalog'

export const movingParts = {
  hood:'Hood',hatch:'Liftgate',fuel:'Fuel door',
  frontL:'Driver door',frontR:'Passenger door',rearL:'Rear left door',rearR:'Rear right door',
  windowFL:'Driver window',windowFR:'Passenger window',windowRL:'Rear left window',windowRR:'Rear right window',
  seatL:'Fold left seat',seatR:'Fold right seat',fuseLid:'Fuse box',
  glovebox:'Glove box',console:'Armrest',cargoFloor:'Cargo floor',airbox:'Air filter box',
}
export type Motion = keyof typeof movingParts
export const motionIds=Object.keys(movingParts) as Motion[]
export type Pose = {photo?:Reference,part:PartId|null, exploded:boolean, open: Motion[],pins:boolean, amount:number}
export const initialPose:Pose={part:null,exploded:false,open:[],pins:true,amount:1}
type StudioPose = {
  open?: Motion[]
  cutaway?: string[]
  near?: number
  driverSeat?: { slide: number; recline: number }
  passengerSlide?: number
  wheelRoll?: Partial<Record<Corner, number>>
}
const byShot = studioPoses as Partial<Record<Reference['id'], StudioPose>>
const studio = (photo?: Reference) => photo && byShot[photo.id]
export const comparisonPose = (photo: Reference): Pose => ({
  ...initialPose, photo, pins: false, open: studio(photo)?.open?.slice() ?? [],
})

// Clear the near door frame or front backrests for the gallery lens.
// Regular orbit and part views always use the full seating assembly.
export const photoNear = (photo?: Reference) => studio(photo)?.near ?? 0.018

// The optical axis of a cropped shot need not hit the frame centre.
// Offsets are measured in pixels of the original photo, from its top left.
// Always undo the previous crop when returning to a centred lens.
export function projectLens(camera: PerspectiveCamera, aspect: number, photo?: Reference) {
  if (photo && 'principalPoint' in photo) {
    const { width, height, principalPoint: [x, y] } = photo
    camera.setViewOffset(width, height, width / 2 - x, height / 2 - y, width, height)
  } else {
    camera.aspect = aspect
    camera.clearViewOffset()
  }
}

export const inPhoto = (component: string, photo?: Reference) =>
  !studio(photo)?.cutaway?.includes(component)

// The armrest shot looks across a reclined driver's seat. Pivot the
// backrest around the recliner and move the base on its runners.
export function seatPosition(component: string, photo?: Reference) {
  const shot = studio(photo)
  if (shot?.passengerSlide && (component === 'Front seatback R' || component === 'Right front seat'))
    return new Matrix4().makeTranslation(shot.passengerSlide, 0, 0)
  const driver = shot?.driverSeat
  if (!driver) return
  if (component === 'Left front seat') return new Matrix4().makeTranslation(driver.slide, 0, 0)
  if (component === 'Front seatback L') {
    const pivot = new Vector3(.1025, .681, .381)
    const m = new Matrix4().makeRotationZ(-driver.recline * Math.PI/180)
    const translation = pivot.clone().sub(pivot.clone().applyMatrix4(m))
    translation.x += driver.slide
    return m.setPosition(translation)
  }
}

export const mainPins:PartId[]=['oil','headlights','frontPads','cvt','tires','tailLights']
export function toggleMotion(open:Motion[],id:Motion):Motion[]{
  if(open.includes(id)){
    const children:Partial<Record<Motion,Motion[]>>={hood:['airbox','fuseLid'],hatch:['cargoFloor'],frontR:['glovebox']}
    return open.filter(p=>p!==id&&!children[id]?.includes(p))
  }
  const parent:Partial<Record<Motion,Motion>>={airbox:'hood',fuseLid:'hood',cargoFloor:'hatch',glovebox:'frontR'}
  return [...new Set([...open,...(parent[id]?[parent[id]]:[]),id])]
}

// Photo-specific wheel orientation. The valve, cover, studs and disc
// rotate about the hub together before the front assembly steers.
// The caliper, pads and knuckle follow steering only.
const rotatingWheel=/^(?:Tire|Rim|Steel wheel|Wheel cover|Lug nuts|Hub|Disc) ([FR][LR])$/
export function wheelPosition(component: string, photo?: Reference) {
  const roll = studio(photo)?.wheelRoll
  if (!roll) return
  const corner = rotatingWheel.exec(component)?.[1] as Corner | undefined
  if (!corner || !roll[corner]) return
  const center = new Vector3(corner[0] === 'F' ? -1.3475 : 1.3225, .351, 0)
  const rotation = new Matrix4().makeRotationZ(roll[corner] * Math.PI/180)
  return rotation.setPosition(center.clone().sub(center.clone().applyMatrix4(rotation)))
}

// The studio front three-quarter shot has the wheels turned toward the
// camera. Rotate each complete hub assembly around its own steering axis.
// Ackermann geometry gives the outer wheel a smaller angle.
export function steerFront(view?:Reference){
  if(!view||!('steering' in view))return
  const inner=view.steering*Math.PI/180
  const pivot=.734
  const outer=Math.atan2(2.67,2.67/Math.tan(inner)+2*pivot)
  function turn(angle:number,z:number) {
    const origin=new Vector3(-1.3475,.351,z)
    const m=new Matrix4().makeRotationY(-angle)
    return m.setPosition(origin.clone().sub(origin.clone().applyMatrix4(m)))
  }
  return { FL:turn(inner,pivot), FR:turn(outer,-pivot) }
}

const steerable=/^(?:Tire|Rim|Steel wheel|Wheel cover|Lug nuts|Hub|Knuckle|Disc|Caliper|Inner pad|Outer pad) (F[LR])$/

type Triple = [number,number,number]
type Metadata = {
  component:string, system:System|'body', explode:Triple,
  part?:PartId, motion?:Motion, mount?:Motion,
  hinge?:Triple, axis?:Triple, swing?:number, slide?:Triple,
  stayFoot?:Triple, stayEye?:Triple, staySleeve?:number[],
  loomFeet?:number[], loomEyes?:number[],
  pressWith?:'seatL'|'seatR', contactRange?:number[],
}
export class Assembly {
  readonly data:Metadata
  private readonly cushions:number[][]=[]
  readonly steeringSide?:'FL'|'FR'
  readonly home:Matrix4
  readonly center:Vector3
  readonly box:Box3
  readonly offset = new Vector3()
  readonly start = new Vector3()
  previouslyVisible=true
  order=0
  readonly target = new Vector3()
  readonly transform = new Matrix4()
  readonly rotation = new Matrix4()
  readonly pivot = new Vector3()
  readonly axis = new Vector3()
  readonly slide = new Vector3()
  angle = 0
  visible=true
  constructor(readonly object:Object3D){
    this.data=object.userData as Metadata
    if(this.data.pressWith)object.traverse(child=>{
      if(child instanceof Mesh&&child.morphTargetInfluences?.length)
        this.cushions.push(child.morphTargetInfluences)
    })
    this.steeringSide=steerable.exec(this.data.component)?.[1] as 'FL'|'FR'|undefined
    this.home=object.matrix.clone()
    this.box=new Box3().setFromObject(object)
    this.center=this.box.getCenter(new Vector3())
    if(this.data.hinge)this.pivot.fromArray(this.data.hinge)
    if(this.data.axis)this.axis.fromArray(this.data.axis)
    if(this.data.slide)this.slide.fromArray(this.data.slide)
    object.matrixAutoUpdate=false
  }
  // Only the soft trim on the moving side compresses. The Blender
  // export supplies the targets and the part of the hinge travel over
  // which each engages. The same weights relax as the backrest rises.
  press(progress:number){
    const range=this.data.contactRange
    if(!range)return
    for(let i=0;i<range.length/2;i++){
      const start=range[i*2], end=range[i*2+1]
      const fraction=Math.min(1,Math.max(0,(progress-start)/(end-start)))
      const weight=.5-.5*Math.cos(Math.PI*fraction)
      for(const weights of this.cushions)weights[i]=weight
    }
  }
  articulation(progress:number,m=this.rotation){
    m.identity()
    if(this.data.hinge){
      // Translate by p - Rp so the hinge stays fixed even when glTF
      // quantization has introduced a different local origin and scale.
      m.makeRotationAxis(this.axis,progress*(this.data.swing??0))
      const delta=this.pivot.clone().applyMatrix4(m).negate().add(this.pivot)
      m.setPosition(delta)
    }else if(this.data.slide){
      m.makeTranslation(this.slide.x*progress,this.slide.y*progress,this.slide.z*progress)
    }
    return m
  }
  position(mount?:Assembly,steering?:ReturnType<typeof steerFront>){
    // Withdraw both inserts along the retaining posts before lowering
    // them. The absolute displacement works in reverse and while scrubbing.
    const {x,y,z}=this.offset
    const down=this.data.component.startsWith('Front insert ')?y*MathUtils.smoothstep(Math.abs(z),.027,.105):y
    const m=this.transform.makeTranslation(x,down,z)
    if(steering&&this.steeringSide)m.multiply(steering[this.steeringSide])
    if(mount)m.multiply(mount.rotation)
    m.multiply(this.rotation)
    this.object.matrix.multiplyMatrices(m,this.home)
    this.object.matrixWorldNeedsUpdate=true
  }
}

export type Corner='FL'|'FR'|'RL'|'RR'
export function cornerFor(part:PartId,previous:Corner,source?:string):Corner {
  const hand=source?.match(/ (?:[FR])?([LR])$/)?.[1]??previous[1]
  let axle=source?.match(/ ([FR])[LR]$/)?.[1]??previous[0]
  if(part.startsWith('rear')||part==='parkingBrake'||part==='tailLights')axle='R'
  if(part.startsWith('front')||part==='steering'||part==='brakeCheck')axle='F'
  return (axle+hand) as Corner
}
export function detailLayout(part:PartId,group:Assembly,corner:Corner='FL'): Vector3|null{
  const {component:name,part:id,system,explode}=group.data
  const chosen=parts[part].system
  const dir=new Vector3(...explode)
  const hand=corner[1]
  const reflected=hand==='R'&&['wheels','brakes','suspension','electrical'].includes(chosen)
  const at=(x:number,y:number,z=0)=>new Vector3(x,y,z*(reflected?-1:1))
  if(chosen==='body'){
    if(id!==part)return null
    const front=part==='frontBumper'
    const d=front?-1:1
    if(name.endsWith('reinforcement'))return at(-d*.59,0)
    if(name.endsWith('absorber'))return at(-d*.29,0)
    if(name==='Grille')return at(-.556,.168)
    if(name==='Front plate bracket')return at(-.697,0)
    if(name==='Lower grille')return at(-.445,-.031)
    if(name.startsWith('Front insert'))return at(-.563,-.164,name.endsWith('L')?.267:-.267)
    if(name==='Rear reflectors')return at(.396,0)
    return at(d*.165,0)
  }
  if(chosen==='wheels'){
    if(!name.endsWith(' '+corner))return null
    if(name.startsWith('Tire'))return at(0,0,.48)
    if(name.startsWith('Rim')||name.startsWith('Steel wheel'))return at(0,0,-.16)
    if(name.startsWith('Wheel cover'))return at(0,0,.244)
    if(name.startsWith('Hub'))return at(0,0,-.526)
    if(name.startsWith('Lug'))return at(0,0,.066)
    return null
  }
  if(chosen==='brakes'){
    if(part==='brakeFluid')return id===part?dir.multiplyScalar(.18):null
    if(part==='lines'&&name==='ABS hydraulics')return at(-.55,-.22,.43)
    if(!name.endsWith(' '+corner))return null
    if(name.startsWith('Hub'))return at(0,0,-.39)
    if(name.startsWith('Disc'))return at(0,0,-.045)
    if(name.startsWith('Inner pad'))return at(-.012,.053,-.252)
    if(name.startsWith('Outer pad'))return at(-.075,0,.123)
    if(name.startsWith('Caliper'))return at(-.104,0,.373)
    if(name.startsWith('Park brake'))return at(-.12,-.157,.728)
    if(name.startsWith('Brake hose'))return at(-.2,.084,.55)
    return null
  }
  if(chosen==='suspension'){
    if(part==='steering'&&name==='EPS rack')return at(0,0,-.19)
    if(!name.endsWith(' '+corner))return null
    if(name.startsWith('Hub'))return at(0,0,.12)
    if(name.startsWith('Strut'))return at(-.035,.06,-.25)
    if(name.startsWith('Spring'))return at(.022,.06,.01)
    if(name.startsWith('Control arm'))return at(0,-.129,-.069)
    if(/^(Tie rod|Toe link)/.test(name))return at(0,0,-.16)
    if(name.startsWith('Knuckle'))return at(0,0,-.04)
    return null
  }
  if(chosen==='engine'){
    if(part==='fuelFilter')return id===part||name==='Fuel tank'?dir.multiplyScalar(.32):null
    if(name==='Bonnet'||id==='fuelFilter'||name==='Fuel tank')return null
    if(part==='plugs'&&name.startsWith('Spark plug'))return dir.multiplyScalar(1.2)
    if(part==='plugs'&&name.startsWith('Coil harness'))return dir.multiplyScalar(1.54)
    if(system==='engine'||id==='alternator')return dir.multiplyScalar(.63)
  }
  if(chosen==='cooling'){
    if(system!=='cooling')return null
    return dir.multiplyScalar(.59)
  }
  if(chosen==='drivetrain'&&system===chosen){
    if(part==='cvt'&&!['cvt','frontDiff'].includes(id??''))return null
    if(part==='rearDiff'&&!(id==='rearDiff'||name.startsWith('Halfshaft R')))return null
    if(part==='frontDiff'&&!(id==='frontDiff'||name.startsWith('Halfshaft F')))return null
    if(part==='driveshaft'&&id==='axles')return null
    return dir.multiplyScalar(.87)
  }
  if(chosen==='electrical'){
    if(part==='headlights'){
      if(id!==part||!name.endsWith(' '+hand))return null
      // The two optical modules live side by side inside the housing.
      // Stagger them vertically in the inspection view so the light pipe
      // and cover can't mask the smaller signal bowl.
      if(name.startsWith('LED'))return at(.566,.014,-.132)
      if(name.startsWith('Reflector'))return at(.145,-.209,.024)
      if(name.startsWith('Projector'))return at(-.076,.127,.046)
      if(name.startsWith('Light guide'))return at(-.775,.154,.103)
      return at(-.995,-.16,.238)
    }
    if(part==='tailLights'){
      if(id!==part||!name.endsWith(' '+hand))return null
      // Short opposing strokes keep the horizontal lens split legible.
      return name.startsWith('Gate light ')?at(.055,.012,-.026):at(-.045,-.012,.036)
    }
    if(name==='Cabin fuse cover')return null
    return id===part?dir.multiplyScalar(.44):null
  }
  if(chosen==='filters'){
    if(part==='airFilter'&&name.startsWith('Air box'))return dir.multiplyScalar(.61)
    if(part==='cabinFilter'&&name==='HVAC housing')return dir.multiplyScalar(.51)
    return id===part?dir.multiplyScalar(.49):null
  }
  return null
}

export function framing(part:PartId|null){
  if(!part)return new Vector3(-6.37,.873,6.08).normalize()
  switch(parts[part].system){
    case 'wheels':return new Vector3(-.91,.28,.716).normalize()
    case 'brakes':return new Vector3(-1,.223,.549).normalize()
    case 'suspension':return new Vector3(-1,.24,.52).normalize()
    case 'drivetrain':return new Vector3(-.55,.66,1).normalize()
    case 'engine':return new Vector3(-1,.725,.52).normalize()
    case 'body':return new Vector3(part==='frontBumper'?-.773:.773,.51,.985).normalize()
    case 'cooling':return new Vector3(-1,.48,.65).normalize()
    case 'electrical':return part==='headlights'?new Vector3(-.65,.245,.996).normalize():new Vector3(part==='tailLights'?1:-1,.427,.69).normalize()
    default:return new Vector3(-.72,.8,.75).normalize()
  }
}
