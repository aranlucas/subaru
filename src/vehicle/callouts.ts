import { Vector3, type PerspectiveCamera } from 'three'
import { parts, type PartId } from '../data/catalog'
import type { Assembly, Corner } from './mechanics'

// Positions in the model's assembled coordinate system. A bounding box
// centre can be in empty space, particularly on a wraparound fascia.
type Marker = [name: string, label: string, anchor?: [number, number, number]]
export const fasciaPieces: Partial<Record<PartId, Marker[]>> = {
  frontBumper: [
    ['Front bumper','Bumper cover',[-2.124,.694,.662]],
    ['Grille','Grille',[-2.311,.89,0]],
    ['Front reinforcement','Reinforcement',[-2.167,.608,.374]],
    ['Front absorber','Absorber',[-2.269,.583,-.238]],
    ['Lower grille','Lower grille',[-2.28,.417,.224]],
    ['Front insert L','Left insert'],
    ['Front insert R','Right insert'],
    ['Front plate bracket','Plate bracket'],
  ],
  rearBumper: [
    ['Rear bumper','Bumper cover',[2.139,.765,.831]],
    ['Rear reinforcement','Reinforcement',[2.147,.637,.369]],
    ['Rear absorber','Absorber',[2.28,.592,-.276]],
    ['Rear reflectors','Reflectors',[2.224,.454,.761]],
  ],
}
// Pin the lens faces. The socket, studs and bracket move their box
// centres far enough inboard for a centre pin to miss the lamp entirely.
export const tailLens:[number,number,number]=[2.145,1.126,.834]
export const gateLens:[number,number,number]=[2.179,1.137,.758]
const rearLamps:Marker[]=[['Tail light','Outer lamp',tailLens],['Gate light','Liftgate lamp',gateLens]]
export function pieceLabel(part:PartId,name:string){
  const base=name.replace(/ (?:[FR])?[LR]$/,'')
  if(part==='tailLights')return rearLamps.find(([id])=>id===base)?.[1]??base
  return fasciaPieces[part]?.find(([id])=>id===name)?.[1]??base
}
function picks(part: PartId|null,corner: Corner, side: string, rear: boolean): Marker[] {
  const s=side==='L'?1:-1
  if(!part) return [
    rear?['Rear bumper','Rear bumper',[2.18,.772,s*.789]]:['Front bumper','Front bumper',[-2.178,.693,s*.63]],
    ['Tire R'+side,'Tires'],
    ['Crankcase','Engine'],
    ['Disc F'+side,'Brakes'],
    rear?['Tail light '+side,'Tail lights',[tailLens[0],tailLens[1],tailLens[2]*s]]:['LED headlight '+side,'Headlights'],
    ['Transmission','Drivetrain'],
    ['Radiator core','Radiator'],
  ]
  if(fasciaPieces[part])return fasciaPieces[part]
  const system=parts[part].system
  const describe=(names:string[]):Marker[]=>names.map(name=>[name+' '+corner,name==='Disc'?'Rotor':name])
  if(system==='brakes'&&part!=='brakeFluid')return describe(['Caliper','Disc','Inner pad','Outer pad','Hub','Park brake','Brake hose'])
  if(system==='wheels')return describe(['Tire','Wheel cover','Rim','Steel wheel','Hub','Lug nuts'])
  if(system==='suspension')return describe(['Strut','Spring','Hub','Control arm','Knuckle','Tie rod'])
  if(part==='tailLights')return rearLamps.map(([name,label,at])=>
    [name+' '+corner[1],label,at&&[at[0],at[1],corner[1]==='L'?at[2]:-at[2]]])
  if(part==='headlights')return ['Projector','Headlight cover','Reflector','Light guide','LED headlight'].map(k=>[k+' '+corner[1],k==='Headlight cover'?'Lens':k])
  return []
}

export function createCallouts(layer: HTMLDivElement,select:(item:Assembly)=>void) {
  const nodes=new Map<string,{button:HTMLButtonElement,line:HTMLElement}>()
  const p=new Vector3()
  const occupied:{x:number,y:number,w:number}[]=[]
  function project(model:Assembly[],part:PartId|null,corner:Corner,view:Vector3,camera:PerspectiveCamera,width:number,height:number) {
    const small=width<575||height<460
    const labels=picks(part,corner,view.z>=0?'L':'R',view.x>.07)
    if(!labels.length)return false
    occupied.length=0
    layer.hidden=false
    const used=new Set<string>()
    const top=small?84:113
    const bottom=height-(small?103:93)
    const positions=labels.flatMap(([name,title,anchor])=>{
      const g=model.find(g=>g.visible&&g.data.component===name)
      if(!g)return []
      if(anchor)p.fromArray(anchor)
      else p.copy(g.center)
      p.applyMatrix4(g.transform).project(camera)
      const x=(1+p.x)*width*.5,y=(1-p.y)*height*.5
      if(Math.abs(p.z)>1||x<4||x>width-4||y<top-22||y>bottom+43)return []
      return [{name,title,g,x,y}]
    })
    for(const {name,title,g,x,y} of positions){
      if(used.size>=(small?(part?4:3):8))break
      const w=Math.ceil(title.length*(small?6.2:7.3)+22)
      const side=x>width*.5?1:-1
      const gap=small?21:45
      const dy=y>height*.535?1:-1
      let best: {x:number,y:number,cost:number}|undefined
      // Choose the nearest free label position, preferring the empty space
      // around the assembly. Preserve legibility as the user orbits.
      for(const d of [side,-side]){
        const cx=Math.max(w/2+9,Math.min(width-w/2-9,x+d*(gap+w/2)))
        for(const v of [1.29,2.12,-1.31,-2.23,.7,3.2,-3.2,4.18,-4.1]){
          const cy=Math.max(top,Math.min(bottom,y+v*dy*gap))
          if(positions.some(a=>Math.abs(cx-a.x)<w*.5+6&&Math.abs(cy-a.y)<22))continue
          if(cx+w*.5>width-76&&cy>height-149)continue
          if(occupied.some(b=>Math.abs(b.x-cx)<(w+b.w)/2+6&&Math.abs(b.y-cy)<(small?27:34)))continue
          const cost=Math.abs(v-1.35)*9+(d===side?0:26)+Math.abs(cy-y-v*dy*gap)
          if(!best||cost<best.cost)best={x:cx,y:cy,cost}
        }
      }
      if(!best)continue
      occupied.push({...best,w})
      used.add(name)
      let item=nodes.get(name)
      if(!item){
        const button=document.createElement('button')
        const line=document.createElement('i')
        button.className='piece-tag'
        button.onclick=()=>select(g)
        layer.append(line,button)
        nodes.set(name,item={line,button})
      }
      const {line,button}=item
      if(button.textContent!==title)button.textContent=title
      button.setAttribute('aria-label',(part?'Inspect ':'Explore ')+title)
      button.hidden=line.hidden=false
      button.style.transform='translate('+best.x+'px,'+best.y+'px) translate(-50%,-50%)'
      const dx=best.x-x,vy=best.y-y
      line.style.cssText='transform:translate('+x+'px,'+y+'px) rotate('+Math.atan2(vy,dx)+'rad);width:'+Math.hypot(dx,vy)+'px'
    }
    for(const [name,item] of nodes)if(!used.has(name))item.button.hidden=item.line.hidden=true
    return true
  }
  return {
    project,
    hide(){layer.hidden=true},
    dispose(){layer.replaceChildren();nodes.clear()},
  }
}
