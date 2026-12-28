import {
  ACESFilmicToneMapping, DirectionalLight, DoubleSide,
  Group, HemisphereLight, Mesh, MeshPhysicalMaterial,
  MeshStandardMaterial, PlaneGeometry, PMREMGenerator, RepeatWrapping,
  Scene, ShaderMaterial, SRGBColorSpace, Texture, TextureLoader, WebGLRenderer,
  type Object3D,
} from 'three'
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js'

export const finishes = {
  'Crystal White Pearl': '#f2f2ed',
  'Ice Silver Metallic': '#b6bcc4',
  'Jasper Green Metallic': '#586553',
  'Horizon Blue Pearl': '#3c678b',
  'Crimson Red Pearl': '#862a34',
  'Magnetite Gray Metallic': '#525761',
  'Crystal Black Silica': '#1a1b1d',
}
export type Paint = keyof typeof finishes
export type Finish = {
  paint: Paint
  lamps: boolean
  tint: number
  wheels: 'Silver' | 'Graphite' | 'Black'
}

export const factoryFinish: Finish = {
  paint: 'Crystal White Pearl', lamps: false, tint: 49, wheels: 'Silver',
}

type FinishType = 'pearl' | 'glass' | 'housing' | 'chrome' | 'rubber'
const vertex = /* glsl */ `
  varying vec2 vXZ;
  void main(){
    vXZ = position.xy;
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.);
  }`

/** A ground shadow in car coordinates. The four smaller patches travel with the tread. */
function contactPatch(tire: boolean) {
  const material = new ShaderMaterial({
    transparent: true, depthWrite: false, uniforms: { strength: { value: 1 } },
    vertexShader: vertex,
    fragmentShader: /* glsl */ `
      varying vec2 vXZ;
      uniform float strength;
      float rect( vec2 p, vec2 bounds, float radius ) {
        vec2 d=abs(p)-bounds+radius;
        return length(max(d,0.0))+min(max(d.x,d.y),0.0)-radius;
      }
      void main() {
        ${tire ? `
          float d = rect(vXZ,vec2(.107,.108),.062);
          float a = .68*exp(-max(0.,d)*8.) + .31*(1.-smoothstep(-.016,.062,d));
        ` : `
          vec2 p=vXZ-vec2(.02,0.);
          float d=rect(p,vec2(1.97,.719),.31);
          float a = .61*exp(-pow(max(0.,d+.02)*2.9,2.))
                 + .33*exp(-pow(max(0.,d+.035)*1.56,2.));
        `}
        gl_FragColor=vec4(vec3(.009,.01,.013),a*strength);
      }`,
  })
  const mesh = new Mesh(tire ? new PlaneGeometry(1.6,1.6) : new PlaneGeometry(8,5),material)
  mesh.rotation.x = -Math.PI/2
  mesh.position.y = .001
  mesh.renderOrder = -5
  return mesh
}

/** The diffuse and rough specular light come from a linear HDR environment.
 * A second high-frequency reflection follows the forest horizon. Separating
 * these lobes keeps the foliage detailed on the windshield without painting
 * tree silhouettes onto the diffuse component. */
function surface(m: MeshStandardMaterial, kind: FinishType, panorama: Texture) {
  m.customProgramCacheKey = () => 'forest-' + kind
  m.onBeforeCompile = (shader) => {
    shader.uniforms.treeLine = {value:panorama}
    shader.fragmentShader = 'uniform sampler2D treeLine;\n'+shader.fragmentShader.replace(
      '#include <opaque_fragment>', /* glsl */ `
        vec3 eye = normalize(vViewPosition);
        float facing = clamp(dot(eye, normal), 0., 1.);
        vec3 r = transformDirectionByInverseViewMatrix(reflect(-eye, normal), viewMatrix);
        vec3 worldPoint = cameraPosition - transformDirectionByInverseViewMatrix(eye, viewMatrix)*length(vViewPosition);
        vec3 ray=normalize(r*5. + worldPoint-vec3(0.,1.,0.));
        vec2 uvForest = vec2(atan(ray.z, ray.x)*0.31830989 + .852,
                            .501 + asin(clamp(ray.y, -.999, .999))*.177);
        vec3 forest = texture2D(treeLine, uvForest).rgb;
        forest=mix(forest,vec3(.14,.174,.205),smoothstep(.72,.992,abs(ray.y)));
        float f = pow(1.-facing,4.);
        float grain = fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5;
        ${kind === 'glass' ? `
          float a = diffuseColor.a;
          vec3 glassTint = mix(vec3(.008,.013,.021), vec3(.027,.045,.064), smoothstep(.1,1.,r.y));
          float rear = smoothstep(.68,.83,a);
          outgoingLight = .035*outgoingLight + glassTint*.49 + (.42-.18*rear+f*.68)*forest;
          diffuseColor.a = clamp(a+.18*f+.11*dot(forest,vec3(.333)), .08,.97);
          if(!gl_FrontFacing){
            outgoingLight = .43*glassTint+.12*forest;
            diffuseColor.a = .19 + .15*rear;
          }
        ` : kind === 'housing' ? `
          outgoingLight = outgoingLight*.25+forest*(.79+f*1.32)+vec3(.012,.052,.091)*pow(facing,7.);
          diffuseColor.a = min(.7, .20+.42*f);
        ` : kind === 'pearl' ? `
          float sheen = mix(.385,.86,f) * (.73+.27*max(0.,r.y));
          float skyWeight = smoothstep(-.15,.42,r.y);
          outgoingLight = outgoingLight * (.825+.076*skyWeight + grain*.032) + forest * sheen;
          outgoingLight *= mix(vec3(.83,.855,.9),vec3(1.),smoothstep(.18,.80,worldPoint.y));
        ` : kind === 'chrome' ? `
          outgoingLight = outgoingLight*.8 + forest*(.69+.8*f) + vec3(.0025);
        ` : `
          outgoingLight *= 1.+grain*.077;
        `}
        #include <opaque_fragment>`)
  }
}

export async function lightStage(renderer:WebGLRenderer, scene:Scene) {
  renderer.toneMapping = ACESFilmicToneMapping
  renderer.toneMappingExposure = .88
  const pmrem = new PMREMGenerator(renderer)
  const sources = Promise.all([
    new HDRLoader().loadAsync('/model/lake.hdr'),
    new TextureLoader().loadAsync('/model/overcast.webp'),
  ])
  const [sky,panorama] = await sources
  panorama.colorSpace = SRGBColorSpace
  panorama.wrapS = RepeatWrapping
  panorama.anisotropy = Math.min(renderer.capabilities.getMaxAnisotropy(), 8)
  const environment = pmrem.fromEquirectangular(sky)
  pmrem.dispose()
  sky.dispose()
  scene.environment = environment.texture
  scene.environmentIntensity = .63
  scene.environmentRotation.y = .78
  const key = new DirectionalLight(0xf4f7ff, 1.62)
  key.position.set(-3,7,2.8)
  const rim = new DirectionalLight(0xbdd8ff,1.88)
  rim.position.set(4,3.4,-4.7)
  const hemisphere = new HemisphereLight(0xeaf3ff,0xb0a9a6,.46)
  const ground = new Group()
  const chassisShadow = contactPatch(false)
  const tireShadows = ['FL','FR','RL','RR'].map(corner => {
    const p = contactPatch(true)
    p.position.x = corner[0]==='F'? -1.3475 : 1.3225
    p.position.z = (corner[1]==='L'?1:-1)*(corner[0]==='F'?.78232:.78486)
    return p
  })
  ground.add(chassisShadow,...tireShadows)
  scene.add(ground,key,rim,hemisphere)
  return {
    panorama,
    shadows(spread:number, intensity:number) {
      ground.visible = intensity > .002
      chassisShadow.material.uniforms.strength.value = intensity*(1-spread*.49)
      for(const [index,shadow] of tireShadows.entries()){
        shadow.material.uniforms.strength.value = intensity
        shadow.position.z = (index%2===0?1:-1)*((index<2?.78232:.78486)+spread*1.349)
      }
    },
    dispose(){
      environment.dispose()
      panorama.dispose()
      for (const patch of [chassisShadow,...tireShadows]){
        patch.geometry.dispose()
        patch.material.dispose()
      }
      scene.environment = null
      scene.remove(ground,key,rim,hemisphere)
    },
  }
}

export function finishCar(root:Object3D,panorama:Texture,settings:Finish) {
  const materials = new Map<string,MeshStandardMaterial>()
  const original = new Set<MeshStandardMaterial>()
  root.traverse((object) => {
    if (!(object instanceof Mesh)) return
    object.castShadow = true
    object.receiveShadow = true
    const source:MeshStandardMaterial = object.material
    const name = source.name
    original.add(source)
    let owner:Object3D|null=object
    while(owner && !owner.userData.component)owner=owner.parent
    const rim=name==='Alloy'&&owner?.userData.component?.startsWith('Rim ')
    const key=name+'-'+source.vertexColors+(rim?'-wheel':'')
    const cached=materials.get(key)
    if(cached) {object.material=cached;return}
    const m=new MeshPhysicalMaterial({
      color:source.color,metalness:source.metalness,roughness:source.roughness,
      transparent:source.transparent,opacity:source.opacity,
      emissive:source.emissive,emissiveIntensity:source.emissiveIntensity,
      vertexColors:source.vertexColors,side:DoubleSide,depthWrite:!source.transparent,
    })
    m.name=rim?'Wheel alloy':name
    if(name==='Crystal White Pearl'){
      m.clearcoat = 1
      m.clearcoatRoughness = .059
      m.roughness = .251
      m.metalness = .255
      m.ior = 1.52
      surface(m,'pearl',panorama)
    } else if (['Side tint','Rear tint','Windshield','Cover lens'].includes(name)){
      m.roughness = .048
      m.metalness = .06
      m.depthWrite = false
      m.transparent = true
      m.forceSinglePass = true
      m.ior = 1.51
      surface(m,name==='Cover lens'?'housing':'glass',panorama)
    } else if (['Chrome','Reflector','Prism','Machined','Smoked chrome','Alloy','Optic','Lamp lens'].includes(name)){
      m.envMapIntensity = 1.19
      m.roughness = Math.min(m.roughness,.195)
      surface(m,'chrome',panorama)
    } else if (['Tire','Tire flank','Tread','Molded rubber'].includes(name)) {
      m.roughness = .66
      surface(m,'rubber',panorama)
    } else if (['Blue','Ruby','Red lens','Gloss','Amber','Handle'].includes(name)){
      m.clearcoat = .93
      m.clearcoatRoughness = .12
    }
    materials.set(key,m)
    object.material=m
  })
  for(const m of original) m.dispose()
  function apply(prefs:Finish){
    for (const m of materials.values()){
      const color=finishes[prefs.paint]
      if(m.name==='Crystal White Pearl'||m.name==='Handle'){
        m.color.set(color)
        m.metalness = prefs.paint==='Crystal White Pearl'?.215:.548
        if(m.name==='Handle')m.color.multiplyScalar(.73)
      }
      if(m.name==='Wheel alloy')m.color.set({Silver:0xe0e0dd,Graphite:0x696e73,Black:0x29292b}[prefs.wheels])
      if(m.name==='Windshield')m.opacity=.355+prefs.tint*.0043
      if(m.name==='Side tint')m.opacity=.361+prefs.tint*.0048
      if(m.name==='Rear tint')m.opacity=.615+prefs.tint*.0037
      if(m.name==='Lamp lens'){
        m.color.set(prefs.lamps?0xf8fcff:0x414957)
        m.emissive.set(0xe2f4ff)
        m.emissiveIntensity=prefs.lamps?5.2:0
      }
      if(m.name==='DRL')m.emissiveIntensity=prefs.lamps?2.8:.13
      if(m.name==='Lamp')m.emissiveIntensity=prefs.lamps?3.3:0
      if(m.name==='Stop')m.emissiveIntensity=prefs.lamps?1.9:.09
    }
  }
  apply(settings)
  return apply
}

