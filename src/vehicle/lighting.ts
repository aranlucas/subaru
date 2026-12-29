import {
  ACESFilmicToneMapping, DirectionalLight, DoubleSide,
  Color, Group, HemisphereLight, Mesh, MeshBasicMaterial, MeshPhysicalMaterial,
  MeshStandardMaterial, PlaneGeometry, PMREMGenerator, RepeatWrapping,
  Scene, ShaderMaterial, SRGBColorSpace, Texture, TextureLoader, WebGLRenderer,
  type Object3D,
} from 'three'
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js'

import { finishes, type Finish } from '../data/finish'
export { factoryFinish, finishes, type Paint, type Finish } from '../data/finish'

type FinishType = 'pearl' | 'glass' | 'housing' | 'chrome' | 'rubber' | 'matte' | 'wheel' | 'garnet' | 'undercarriage' | 'cladding'
const vertex = /* glsl */ `
  varying vec2 vXZ;
  void main(){
    vXZ = position.xy;
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.);
  }`

/** A ground shadow in car coordinates. The four smaller patches travel with the tread. */
function contactPatch(tire: boolean) {
  const material = new ShaderMaterial({
    transparent: true, depthWrite: false, uniforms: { strength: { value: 1 },studio:{value:0} },
    vertexShader: vertex,
    fragmentShader: /* glsl */ `
      varying vec2 vXZ;
      uniform float strength;
      uniform float studio;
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
          float soft=rect(p,vec2(2.16,.803),.56);
          float core=.58*exp(-pow(max(0.,soft+.012)*8.4,2.));
          float penumbra=.34*exp(-pow(max(0.,soft+.04)*3.9,2.));
          a=mix(a,core+penumbra,studio);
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
    shader.uniforms.studio = panorama.userData.studio
    shader.uniforms.assembled = panorama.userData.assembled
    shader.fragmentShader = 'uniform sampler2D treeLine; uniform float studio; uniform float assembled;\n'+shader.fragmentShader.replace(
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
        // Large horizontal softboxes, with a dark flag along the belt line.
        float skyStrip = smoothstep(.21,.41,ray.y) * (1.-smoothstep(.65,.975,ray.y));
        float strip = smoothstep(.23,.27,ray.y) * (1.-smoothstep(.375,.405,ray.y));
        float over = smoothstep(.72,.99,ray.y);
        vec3 softbox = vec3(.027,.025,.024) +
          vec3(.44,.424,.39)*skyStrip + vec3(.47,.46,.447)*strip +
          vec3(.27,.25,.24)*over + vec3(.09)*smoothstep(.18,.55,-ray.y);
        forest=mix(forest,softbox,studio);
        float f = pow(1.-facing,4.);
        float grain = fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5;
        ${kind === 'glass' ? `
          float a = diffuseColor.a;
          vec3 glassTint = mix(vec3(.012,.013,.015), vec3(.043,.055,.063), smoothstep(.1,1.,r.y));
          float rear = smoothstep(.64,.725,a);
          outgoingLight = .028*outgoingLight + glassTint*.51 + (.34-.205*rear+f*.54)*forest;
          diffuseColor.a = clamp(a+.18*f+.11*dot(forest,vec3(.333)), .08,.97);
          if(studio>.5){
            float gradient = smoothstep(.01,.91,ray.y);
            float band=1.-smoothstep(.015,.26,abs(worldPoint.y-1.263-.064*worldPoint.x));
            float side=smoothstep(.46,.91,abs(ray.z));
            float softshade=smoothstep(.04,.38,ray.y)*(1.-smoothstep(.48,.86,ray.y));
            float corner=smoothstep(.75,1.61,worldPoint.x);
            float haze=.007+.01*gradient+.01*skyStrip+.009*softshade;
            float windowCard=band*(.46+.54*side)*(.035+.136*side);
            float sweep=1.-smoothstep(.06,.74,abs(worldPoint.z+.52));
            float reflection=(haze+windowCard)*(.84-.233*rear)+.024*sweep*gradient*rear;
            outgoingLight=vec3(reflection,reflection*.98,reflection*1.022);
            diffuseColor.a=clamp(a+.074+.132*f+.13*side+.057*corner,.47,.803);
          }
          if(!gl_FrontFacing){
            outgoingLight = .43*glassTint+.12*forest;
            diffuseColor.a = .19 + .15*rear;
            if(studio>.5){
              outgoingLight=vec3(.009,.009,.011);
              diffuseColor.a=.689;
            }
          }
        ` : kind === 'housing' ? `
          outgoingLight = outgoingLight*.25+forest*(.79+f*1.32)+vec3(.012,.052,.091)*pow(facing,7.);
          diffuseColor.a = min(.7, .20+.42*f);
          if(studio>.5){
            diffuseColor.a=.12+.38*f;
            outgoingLight=vec3(.021)+.26*softbox+.235*outgoingLight;
          }
        ` : kind === 'pearl' ? `
          float sheen = mix(.174,.59,f) * (.69+.31*max(0.,r.y));
          float skyWeight = smoothstep(-.15,.42,r.y);
          outgoingLight = outgoingLight * (.902+.07*skyWeight + grain*.019) + forest * sheen;
          if(studio>.5) {
            float h=smoothstep(.38,1.17,worldPoint.y);
            float wall=smoothstep(.57,.9,abs(ray.z));
            float flag=smoothstep(-.08,.22,ray.y);
            vec3 pillar=mix(vec3(.84,.818,.77),vec3(.925,.916,.875),flag);
            outgoingLight=outgoingLight*pillar*(.56+.377*h)+softbox*(.18+wall*.37);
            // Narrow parallel cards pick up the pressed character lines.
            float lobe=1.-smoothstep(.04,.135,abs(ray.y-.378));
            outgoingLight+=vec3(.48,.47,.456)*lobe*(.17+.83*wall);
            float shade=1.-smoothstep(.038,.153,abs(ray.y+.38));
            outgoingLight*=1.-.17*shade;
            float cowl=smoothstep(.9,1.08,worldPoint.y)*(1.-smoothstep(-1.98,-.86,worldPoint.x));
            outgoingLight*=1.-cowl*(.195-.115*strip);

          }
          outgoingLight *= mix(vec3(.826,.83,.83),vec3(1.018,1.,.972),smoothstep(.18,.80,worldPoint.y));
        ` : kind === 'chrome' ? `
          outgoingLight = outgoingLight*.8 + forest*(.69+.8*f) + vec3(.0025);
        ` : kind === 'matte' ? `
          outgoingLight*=.144+f*.39;
        ` : kind==='undercarriage' ? `
          float below = 1.-smoothstep(.27,.52,worldPoint.y);
          float center = 1.-smoothstep(.61,.81,abs(worldPoint.z));
          float cove = 1.-smoothstep(.32,.74,-eye.y);
          outgoingLight *= 1.-assembled*below*center*cove*.93;
        ` : kind==='cladding' ? `
          outgoingLight *= mix(.84,.69,studio);
        ` : kind==='garnet' ? `
          outgoingLight*=vec3(.66,.29,.26);
          outgoingLight+=vec3(.267,.124,.107)*pow(smoothstep(.41,.86,ray.y),3.)*(.35+f);
        ` : kind==='wheel' ? `
          float polish=smoothstep(.165,.349,ray.y)*(1.-smoothstep(.5,.8,ray.y));
          outgoingLight=outgoingLight*(.6+.14*f)+vec3(.21)*polish;
        ` : `
          outgoingLight *= (.602-.195*studio)*(1.+grain*.077);
        `}
        #include <opaque_fragment>`)
  }
}

// A photographic cyclorama for the registered views. Capture only on
// demand. The regular viewer never pays for a second environment map.
function studioEnvironment(renderer: WebGLRenderer){
  const rig=new Scene()
  rig.background = new Color(.058,.055,.058)
  const plane = new PlaneGeometry(1,1)
  const cards:MeshBasicMaterial[]=[]
  function card(x:number,y:number,z:number,w:number,h:number,level:number){
    const material = new MeshBasicMaterial({color:new Color(level,level*.985,level*.953),side:DoubleSide,toneMapped:false})
    cards.push(material)
    const mesh = new Mesh(plane,material)
    mesh.position.set(x,y,z)
    mesh.scale.set(w,h,1)
    mesh.lookAt(0,0,0)
    rig.add(mesh)
  }
  card(0,6,.02,14,11,1.55)
  card(0,-5,.02,23,23,.38)
  for(const s of [-1,1]){
    card(0,2.9,5.1*s,17,2.2,3.91)
    card(1,-1.9,4.9*s,14,.82,.68)
    card(s*5,2.62,0,9,2.76,3.86)
    card(s*4.79,.996,.01,8.2,.195,6.05)
    card(s*4,-1.86,.52,10,1.42,.61)
  }
  const generator=new PMREMGenerator(renderer)
  const map=generator.fromScene(rig,.038,.1,37)
  generator.dispose()
  for(const card of cards)card.dispose()
  plane.dispose()
  return map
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
  panorama.userData.studio={value:0}
  panorama.userData.assembled={value:1}
  panorama.colorSpace = SRGBColorSpace
  panorama.wrapS = RepeatWrapping
  panorama.anisotropy = Math.min(renderer.capabilities.getMaxAnisotropy(), 8)
  const environment = pmrem.fromEquirectangular(sky)
  pmrem.dispose()
  sky.dispose()
  scene.environment = environment.texture
  scene.environmentIntensity = .63
  scene.environmentRotation.y = .78
  const key = new DirectionalLight(0xfff9ef, 1.68)
  key.position.set(-3,7,2.8)
  const rim = new DirectionalLight(0xe1edff,1.44)
  rim.position.set(4,3.4,-4.7)
  const hemisphere = new HemisphereLight(0xf3f6ff,0xcfc5b6,.57)
  // Large softboxes in the HDR are supplemented by a low neutral return.
  // This lifts the gate pressings and chrome on the unlit side of the car.
  const bounce = new DirectionalLight(0xfff6e5,1.035)
  bounce.position.set(6,1.35,2.91)
  const ground = new Group()
  const chassisShadow = contactPatch(false)
  const tireShadows = ['FL','FR','RL','RR'].map(corner => {
    const p = contactPatch(true)
    p.position.x = corner[0]==='F'? -1.3475 : 1.3225
    p.position.z = (corner[1]==='L'?1:-1)*(corner[0]==='F'?.78232:.78486)
    return p
  })
  ground.add(chassisShadow,...tireShadows)
  scene.add(ground,key,rim,hemisphere,bounce)
  let studioMap:ReturnType<typeof studioEnvironment>|undefined
  return {
    panorama,
    studio(active:boolean){
      if(!!panorama.userData.studio.value===active)return
      if(active&&!studioMap)studioMap=studioEnvironment(renderer)
      scene.environment=active?studioMap!.texture:environment.texture
      scene.environmentIntensity=active?.816:.63
      scene.environmentRotation.y=active?0:.78
      renderer.toneMappingExposure=active?1.0:.88
      key.intensity=active?1.14:1.68
      rim.intensity=active?.79:1.44
      hemisphere.intensity=active?.24:.57
      bounce.intensity=active?.67:1.035
      panorama.userData.studio.value=active?1:0
      for(const patch of [chassisShadow,...tireShadows])patch.material.uniforms.studio.value=active?1:0
    },
    shadows(spread:number, intensity:number) {
      panorama.userData.assembled.value = intensity * Math.max(0,1-spread*2.1)
      ground.visible = intensity > .002
      chassisShadow.material.uniforms.strength.value = intensity*(1-spread*.49)
      for(const [index,shadow] of tireShadows.entries()){
        shadow.material.uniforms.strength.value = intensity
        shadow.position.z = (index%2===0?1:-1)*((index<2?.7825:.785)+spread)
      }
    },
    dispose(){
      studioMap?.dispose()
      environment.dispose()
      panorama.dispose()
      for (const patch of [chassisShadow,...tireShadows]){
        patch.geometry.dispose()
        patch.material.dispose()
      }
      scene.environment = null
      scene.remove(ground,key,rim,hemisphere,bounce)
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
    m.name=rim||name==='Wheel cover'?'Wheel alloy':name
    if(['Slat','Air guide','Blackout','Louver edge','Gap','Liner'].includes(name)){
      surface(m,'matte',panorama)
      m.envMapIntensity=.19
      m.roughness=Math.max(.48,m.roughness)
    }else if(name==='Wheel cover'){
      surface(m,'wheel',panorama)
      m.envMapIntensity=.74
      m.metalness=.69
      m.roughness=.31
    }else if(name==='Crystal White Pearl'){
      m.clearcoat = 1
      m.clearcoatRoughness = .113
      m.roughness = .284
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
    } else if(['Blue','Ruby','Red lens','Gloss','Amber','Handle'].includes(name)){
      m.envMapIntensity=['Red lens','Ruby','Gloss'].includes(name)?.47:.91
      m.clearcoat = .93
      m.clearcoatRoughness = .12
    }
    if(['Cast','Steel','Gunmetal','Brushed'].includes(name))surface(m,'undercarriage',panorama)
    if(['Trim','Satin','Gloss'].includes(name))surface(m,'cladding',panorama)
    if(m.name==='Gloss')m.clearcoat=.23
    if(['Trim','Satin','Steel','Gunmetal','Brushed','Cast','Upholstery','Headliner'].includes(m.name))m.envMapIntensity=.65
    if(m.name==='Ruby'||m.name==='Red lens'){m.clearcoat=.68;m.clearcoatRoughness=.074;surface(m,'garnet',panorama)}
    materials.set(key,m)
    object.material=m
  })
  for(const m of original) m.dispose()
  function apply(prefs:Finish){
    for (const m of materials.values()){
      const color=finishes[prefs.paint]
      if(m.name==='Crystal White Pearl'||m.name==='Handle'){
        m.color.set(color)
        m.metalness = prefs.paint==='Crystal White Pearl'?.144:.548
        if(m.name==='Handle')m.color.multiplyScalar(.73)
      }
      if(m.name==='Wheel alloy')m.color.set({Silver:0xbababa,Graphite:0x696e73,Black:0x29292b}[prefs.wheels])
      if(m.name==='Windshield')m.opacity=.355+prefs.tint*.0043
      if(m.name==='Side tint')m.opacity=.361+prefs.tint*.0048
      if(m.name==='Rear tint')m.opacity=.534+prefs.tint*.00388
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

