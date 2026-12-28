import { Vector3 } from 'three'
import type { Assembly,Corner } from './mechanics'
import type { PartId } from '../data/catalog'

// The overview pulls out service assemblies as units. Their own close-ups
// separate the individual fasteners, lenses, pads, fan pack and filter media.
export function overviewOffset(g:Assembly):Vector3 {
  const {component:n,part,system,explode}=g.data
  const side=/ (?:[FR])?R\d?$/.test(n)?-1:1
  const axle=n.endsWith('FL')||n.endsWith('FR')?-1:1
  const local=(x:number,y:number,z=0)=>new Vector3(x,y,z*side)
  if(n.startsWith('Tire '))return local(0,0,1.72)
  if(n.startsWith('Rim '))return local(0,0,1.18)
  if(n.startsWith('Lug nuts'))return local(0,0,1.45)
  if(n.startsWith('Hub '))return local(0,0,.32)
  if(n.startsWith('Disc '))return local(0,0,.694)
  if(n.startsWith('Inner pad'))return local(0,0,.50)
  if(n.startsWith('Outer pad'))return local(0,0,.811)
  if(n.startsWith('Caliper '))return local(.17,.107,.92)
  if(n.startsWith('Brake hose'))return local(.13,.16,.48)
  if(n.startsWith('Park brake'))return local(.29,.15,.695)
  if(n.startsWith('Control arm'))return local(0,-.074,.21)
  if(n.startsWith('Strut ')||n.startsWith('Spring '))return local(0,.24,.42)
  if(n.startsWith('Arch '))return local(.153*axle,.568,.746)
  if(n.startsWith('Fender '))return local(-.181,.57,.715)
  if(n.startsWith('Quarter '))return local(.324,.58,.723)
  if(n.startsWith('Pillars '))return local(0,.919,.32)
  if(n.startsWith('Skirt '))return local(0,.132,.641)
  if(n.startsWith('Front door '))return local(-.132,.63,1.038)
  if(n.startsWith('Rear door '))return local(.159,.63,1.038)
  if(n.startsWith('Front window '))return local(-.132,.88,1.038)
  if(n.startsWith('Rear window '))return local(.159,.88,1.038)
  if(n.startsWith('Roof rail'))return local(0,1.516,.16)
  if(n.startsWith('Gate light '))return local(1.056,.662,.102)
  if(n.startsWith('Tail light '))return local(.979,.58,.637)
  if(n==='Roof panel')return local(0,1.174)
  if(n==='Bonnet')return local(-.662,1.388)
  if(n==='Windshield')return local(-.352,.898)
  if(n==='Front wipers')return local(-.606,.857)
  if(n==='Liftgate')return local(.935,.703)
  if(n==='Rear wiper')return local(1.224,.774)
  if(n==='Rear bumper')return local(1.044,.014)
  if(n==='Front bumper')return local(-1.372,.003)
  if(n==='Grille')return local(-1.543,.551)
  if(n==='Fuel door')return new Vector3(.337,.58,-.914)
  if(part==='headlights'){
    const i=['LED','Reflector','Projector','Light guide','Headlight cover'].findIndex(k=>n.startsWith(k))
    return local(-.87-i*.107,.582,.521+.036*i)
  }
  if(system==='cooling')return new Vector3(-.824,.22,0).addScaledVector(new Vector3(...explode),.45)
  if(system==='engine'&&part!=='fuelFilter'||part==='alternator')
    return new Vector3(-.359,.455,0).addScaledVector(new Vector3(...explode),.62)
  if(n==='Air filter'||n.startsWith('Air box')||n.startsWith('Air inlet'))
    return new Vector3(-.215,.4,-.54).addScaledVector(new Vector3(...explode),.93)
  if(part==='battery'||part==='fuses'||part==='washer')
    return new Vector3(-.214,.486,.48).addScaledVector(new Vector3(...explode),.68)
  if(n==='Dashboard')return new Vector3(-.03,.465,0)
  if(n==='Temporary spare')return local(.263,.53)
  if(n==='Cargo cover')return local(.277,.949)
  if(n==='Transmission'||n==='CVT bell'||n==='CVT pan')return new Vector3(-.194,.091,0).addScaledVector(new Vector3(...explode),.632)
  return new Vector3(...explode)
}

export function focusPiece(part:PartId,groups:Assembly[]){
  const candidates=groups.filter(g=>g.visible && (g.data.part===part||part==='brakeCheck'&&g.data.component.startsWith('Disc')))
  const preferred=candidates.find(g=>/^(Outer pad|Projector|Tire|Rim|Crankcase|Transmission|Air filter|Radiator core|Strut|Accessory belt|Expansion tank|Spark plug|Control arm|Tail light|Relay tray)/.test(g.data.component))
  return preferred??candidates[0]
}

// A wheel must pull outwards before the caliper and rotor are exposed.
export function releaseWheel(g:Assembly,corner:Corner,progress:number){
  if(!g.data.component.endsWith(' '+corner)||!/^(Rim |Tire |Lug nuts)/.test(g.data.component))return
  const separation=g.data.component.startsWith('Lug nuts')?.97:.735
  g.offset.z+=(corner[1]==='L'?1:-1)*separation*progress
}

