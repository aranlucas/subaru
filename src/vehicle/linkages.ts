import { CylinderGeometry, Group, Mesh, MeshStandardMaterial, Vector3 } from 'three'
import type { Assembly, Motion } from './mechanics'

const up=new Vector3(0,1,0)
const direction=new Vector3()
const point=new Vector3()
function span(mesh:Mesh,first:Vector3,last:Vector3){
  direction.subVectors(last,first)
  mesh.position.lerpVectors(first,last,.5)
  mesh.scale.y=direction.length()
  mesh.quaternion.setFromUnitVectors(up,direction.normalize())
}

// Both ends remain on their respective brackets at every angle.
export function makeLinkages(motions:Map<Motion,Assembly>){
  const root = new Group()
  const sleeveGeometry = new CylinderGeometry(.010,.010,1,12)
  const rodGeometry = new CylinderGeometry(.005,.005,1,12)
  const black = new MeshStandardMaterial({color:0x202024,roughness:.44,metalness:.22})
  const silver = new MeshStandardMaterial({color:0xafb4bb,roughness:.26,metalness:.76})
  const hatch=motions.get('hatch')!
  const jaws=[-1,1].map(side=>{
    // Both brackets are authored in the Blender rig, in the closed position.
    const foot = new Vector3().fromArray(hatch.data.stayFoot!)
    const mount = new Vector3().fromArray(hatch.data.stayEye!)
    foot.z *= side
    mount.z *= side
    const piston=new Mesh(rodGeometry,silver)
    const cylinder=new Mesh(sleeveGeometry,black)
    root.add(piston,cylinder)
    const join=new Vector3()
    return ()=>{
      point.copy(mount).applyMatrix4(hatch.transform)
      join.copy(foot).sub(point).setLength(.305).add(point)
      span(cylinder,point,join)
      span(piston,join,foot)
    }
  })
  const prop = new Mesh(rodGeometry,silver)
  const stayFoot=new Vector3(-1.812,.893,.569)
  const stayEnd=new Vector3(-1.88,1.011,.542)
  root.add(prop)
  return {root,update(assembled:boolean){
    root.visible=assembled
    if(!assembled)return
    for(const jaw of jaws)jaw()
    const hood=motions.get('hood')!
    prop.visible=hood.angle>.2
    if(prop.visible)span(prop,stayFoot,point.copy(stayEnd).applyMatrix4(hood.transform))
  },dispose(){
    sleeveGeometry.dispose()
    rodGeometry.dispose()
    black.dispose()
    silver.dispose()
  }}
}

