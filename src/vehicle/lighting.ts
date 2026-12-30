import {
  ACESFilmicToneMapping, DirectionalLight, DoubleSide,
  Color, Group, HemisphereLight, Mesh, MeshBasicMaterial, MeshPhysicalMaterial,
  MeshStandardMaterial, PlaneGeometry, PMREMGenerator, RepeatWrapping,
  Scene, ShaderMaterial, SRGBColorSpace, Texture, TextureLoader, WebGLRenderer,
  type Object3D,
} from 'three'
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js'

import { cabinFinish, cabinResponse } from './cabinMaterials'
import { finishes, type Finish } from '../data/finish'
export { factoryFinish, finishes, type Paint, type Finish } from '../data/finish'

type FinishType = 'interior' | 'garnish' | 'carpet' | 'wing' | 'frame' | 'louver' | 'ceramic' | 'reveal' | 'lampCase' | 'lightPipe' | 'projector' | 'windshield' | 'pearl' | 'glass' | 'housing' | 'chrome' | 'rubber' | 'matte' | 'wheel' | 'steelRim' | 'garnet' | 'undercarriage' | 'cladding' | 'cloth' | 'enamel' | 'mirror' | 'reflector' | 'plate' | 'marker' | 'mirrorCap' | 'letter' | 'indicator' | 'blade' | 'rearLens' | 'reverseLens' | 'redPrism'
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
          float tread = rect(vXZ,vec2(.087,.092),.044);
          a=mix(a,.67*(1.-smoothstep(-.047,.103,tread)),studio);
        ` : `
          vec2 p=vXZ-vec2(.02,0.);
          float d=rect(p,vec2(1.97,.719),.31);
          float a = .61*exp(-pow(max(0.,d+.02)*2.9,2.))
                 + .33*exp(-pow(max(0.,d+.035)*1.56,2.));
          if(studio>.5){
            // The catalogue angles use different studio light positions.
            // Work in the ground plane. Soften the far penumbra and keep
            // the near edge narrow where it touches the front tread.
            vec2 view=normalize(cameraPosition.xz);
            float rear=step(0.,view.x);
            float side=abs(view.y);
            vec2 ground=vec2(vXZ.x,-vXZ.y);
            if(side<.18){
              ground.x-=.103;
              ground.x-=rear*.122*ground.y;
              if(ground.x<0.)ground.x*=1.-.44*rear;
              float soft=rect(ground,vec2(1.614,.86),.14);
              float width=mix(.083,.181,rear);
              a=.991*(1.-smoothstep(-width,width,soft));
            }else if(side<.86){
              float nearSide=ground.y*sign(view.y);
              ground.x+=sign(view.x)*.443*max(0.,nearSide-.081)-.069;
              float soft=rect(ground,vec2(1.841,.831),.237);
              float width=.308*clamp(1.-.857*nearSide,.61,1.32);
              a=.991*(1.-smoothstep(-width,width,soft));
            }else{
              // In profile a low, broad bank casts the shadow across
              // the floor beyond the rocker panel.
              vec2 floorPoint=ground/(1.-ground.y/abs(cameraPosition.z));
              floorPoint.y=floorPoint.y*1.91+.92;
              float soft=rect(floorPoint,vec2(1.995,2.146),1.25);
              float lateral=smoothstep(1.41,2.14,abs(floorPoint.x));
              float softness=mix(.515,.39,lateral);
              float width=.36*pow(min(1.,abs(floorPoint.y)*.461),2.21);
              a=.985*(1.-width)*(1.-smoothstep(-softness,softness,soft-.14+.16*lateral));
              a*=1.-smoothstep(1.79,2.342,abs(floorPoint.x));
            }
          }
        `}
        gl_FragColor=vec4(vec3(.009,.01,.013),a*strength);
      }`,
  })
  const mesh = new Mesh(tire ? new PlaneGeometry(1.6,1.6) : new PlaneGeometry(8,18),material)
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
    if(kind==='rearLens'||kind==='reverseLens'||kind==='lightPipe'){
      // Moulded prisms stay fixed to each assembly, even while the gate
      // rotates. Undo the GLB's per-node position quantisation scale.
      shader.vertexShader='varying vec3 lampPoint;\n'+shader.vertexShader.replace(
        '#include <begin_vertex>',`#include <begin_vertex>
        lampPoint = position * length(modelMatrix[0].xyz);`)
      shader.fragmentShader='varying vec3 lampPoint;\n'+shader.fragmentShader
    }
    if(kind==='interior'){
      shader.uniforms.finishCode={value:cabinFinish[m.name]}
      shader.vertexShader='varying vec3 localPoint;\n'+shader.vertexShader.replace(
        '#include <begin_vertex>',`#include <begin_vertex>
        localPoint=position*length(modelMatrix[0].xyz);`)
      shader.fragmentShader='uniform float finishCode; varying vec3 localPoint;\n'+shader.fragmentShader
    }
    shader.uniforms.cabin = panorama.userData.cabin
    shader.uniforms.treeLine = {value:panorama}
    shader.uniforms.studio = panorama.userData.studio
    shader.uniforms.assembled = panorama.userData.assembled
    if(kind==='interior'||kind==='carpet'){
      shader.uniforms.gateLight=panorama.userData.gateLight
      shader.fragmentShader='uniform float gateLight;\n'+shader.fragmentShader
    }
    shader.fragmentShader = 'uniform sampler2D treeLine; uniform float studio; uniform float cabin; uniform float assembled;\n'+shader.fragmentShader.replace(
      '#include <opaque_fragment>', /* glsl */ `
        vec3 eye = normalize(vViewPosition);
        float facing = clamp(dot(eye, normal), 0., 1.);
        vec3 r = transformDirectionByInverseViewMatrix(reflect(-eye, normal), viewMatrix);
        vec3 sight = transformDirectionByInverseViewMatrix(eye, viewMatrix);
        vec3 worldPoint = cameraPosition - sight*length(vViewPosition);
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
          vec3(.45,.437,.415)*skyStrip + vec3(.47,.46,.447)*strip +
          vec3(.27,.25,.24)*over + vec3(.09)*smoothstep(.18,.55,-ray.y);
        forest=mix(forest,softbox,studio);
        float f = pow(1.-facing,4.);
        float grain = fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5;
        ${kind === 'interior' ? cabinResponse : kind === 'glass' || kind === 'windshield' ? `
          float a=diffuseColor.a;
          bool screenSide=abs(transformDirectionByInverseViewMatrix(normal,viewMatrix).z)>.64;
          vec3 glassTint=mix(vec3(.012,.013,.015),vec3(.043,.055,.063),smoothstep(.1,1.,r.y));
          float rear=smoothstep(.64,.725,a);
          outgoingLight=.028*outgoingLight+.51*glassTint+(.34-.205*rear+.54*f)*forest;
          diffuseColor.a=clamp(a+.18*f+.11*dot(forest,vec3(.333)),.08,.97);
          if(studio>.5){
            float high=smoothstep(1.29,1.635,worldPoint.y);
            float oblique=smoothstep(.11,.49,abs(sight.z));
            float reflection;
            ${kind==='windshield'?`
              // The raked screen picks up a long flag across the top
              // and the edge of each high softbox beside the pillars.
              float flag=smoothstep(1.438,1.57,worldPoint.y);
              float wing=smoothstep(.19,.728,abs(worldPoint.z));
              float band=1.-smoothstep(.022,.16,abs(abs(ray.z)-.675));
              float cloud=smoothstep(.18,.91,ray.y);
              float bank=smoothstep(.37,.86,abs(sight.z))*smoothstep(.03,.481,worldPoint.z*sign(-sight.z));
              reflection=(.049+.024*cloud+.132*band+.126*wing*wing+.21*bank)*(1.-.11*flag);
              reflection+=.01*(1.-oblique)*cloud+.014*oblique;
              float overhead=1.-smoothstep(.023,.063,abs(worldPoint.y-1.516+.039*wing));
              float pillarFlag=1.-smoothstep(.01,.115,abs(abs(worldPoint.z)-.523));
              reflection+=.084*overhead+.095*pillarFlag;
              reflection*=.51+.31*oblique;
              // Tall banks along the sides of the light tent catch the
              // rounded A-post. The broad part of the glass stays dark.
              float softEdge=1.-smoothstep(.033,.103,abs(abs(ray.z)-.72));
              reflection+=.19*softEdge*wing*(1.-flag);
              // The high, raked view past the open hood sees the ceiling
              // diffuser in the glass, including the bright side returns.
              float ceiling=smoothstep(.105,.325,sight.y)*smoothstep(.63,.92,-sight.x);
              reflection+=ceiling*(.174+.186*wing+.144*band+.05*cloud);
              a+=-.158-.093*oblique+.152*flag+.099*bank+.152*ceiling;
            `:`
              if(screenSide){
                // A broad side diffuser and the dark upper barn door
                // are reflected by the changing tumblehome of the glass.
                float edge=1.-smoothstep(.42,.97,abs(ray.z));
                float sideLight=smoothstep(-.12,.35,ray.y);
                float slope=worldPoint.y-.046*worldPoint.x+.132*ray.x;
                float diffuser=1.-smoothstep(1.269,1.648,slope);
                float pillar=1.-smoothstep(.0,.28,abs(abs(ray.z)-.865));
                reflection=.052+.124*diffuser+.043*sideLight+.037*edge+
                           .029*pillar-.037*high;
                reflection*=1.-.296*rear;
                a-=.033+.009*rear+.063*diffuser;
              }else{
                // A lower, wider bank of light faces the backlight.
                float pillar=smoothstep(.27,.63,abs(worldPoint.z));
                float curved=smoothstep(-.016,.62,ray.y);
                float rake=1.-smoothstep(.20,.69,abs(ray.z));
                reflection=.033+.032*curved+.094*pillar+.018*rake+.023*oblique;
                a-=.372-.228*high+.058*oblique;
              }
            `}
            outgoingLight=vec3(reflection,reflection*.997,reflection*1.012);
            diffuseColor.a=clamp(a+.11*f,.145,.82);
          }
          if(!gl_FrontFacing){
            outgoingLight=.43*glassTint+.12*forest;
            diffuseColor.a=.19+.15*rear;
            if(studio>.5){
              outgoingLight=vec3(.011,.011,.012);
              // The ray has already crossed a pane when seen from outside.
              // The cabin cameras look through only one piece of glass.
              float pass=smoothstep(.32,.82,abs(sight.x));
              float shade=screenSide?.078+.09*pass:.173+.108*pass;
              diffuseColor.a=mix(shade,.004,cabin);
            }
          }
        ` : kind === 'projector' ? `
          // The projector is a convex glass element over a dark recess.
          // Retain the source radiance when the lamps are turned on.
          float edge=pow(1.-facing,1.39);
          // Broad fill inside the cup, with a pair of off-axis specular
          // highlights on the spherical cap. Keep the environment dim
          // at normal incidence so the studio strip doesn't cut the pupil.
          float spot=1.-smoothstep(.012,.109,length(ray.yz-vec2(.56,.21)));
          float glint=1.-smoothstep(.008,.062,length(ray.yz-vec2(.34,-.35)));
          float arc=1.-smoothstep(.02,.16,abs(ray.y-.53+.15*ray.z));
          float fill=1.-smoothstep(.18,.94,length(ray.yz-vec2(-.19,.32)));
          vec3 optic=vec3(.027,.03,.035)+vec3(.036,.035,.032)*fill
            +forest*(.023+.29*edge)+vec3(.014,.029,.046)*arc;
          outgoingLight=optic+vec3(.5,.57,.69)*(spot+.74*glint)
            +totalEmissiveRadiance;
        ` : kind === 'ceramic' ? `
          // A ceramic band is opaque but carries the same moving
          // reflections as the clear part of the adjoining window.
          vec3 n=transformDirectionByInverseViewMatrix(normal,viewMatrix);
          float side=smoothstep(.7,.95,abs(n.z));
          float sheen=smoothstep(.09,.74,ray.y);
          float high=smoothstep(1.21,1.617,worldPoint.y);
          vec3 neutral=vec3(.994,.994,1.019);
          outgoingLight=neutral*(.012+.003*side)+forest*(.079+.19*f);
          if(studio>.5){
            float strip=1.-smoothstep(.04,.22,abs(abs(ray.z)-.897));
            outgoingLight=neutral*(.041+.018*sheen+.027*side*strip+.024*side*high+.027*f);
          }
        ` : kind === 'reveal' ? `
          // The painted returns shield the seal from the rear. Looking
          // along the body reveals the dark channel in the side view.
          float rim=smoothstep(.49,.987,abs(sight.x));
          outgoingLight=mix(vec3(.041),vec3(.52,.51,.485),rim)*(.68+.32*studio);
        ` : kind === 'lampCase' ? `
          // A broad fill card reveals the moulded shapes inside the
          // detached unit without lighting up the fitted reflector well.
          float fill=1.-assembled;
          float keySide=smoothstep(-.94,.68,ray.y);
          outgoingLight=(.41+.65*fill)*outgoingLight
            +fill*(vec3(.006+.024*keySide)+.061*forest+vec3(.023)*f);
        ` : kind === 'lightPipe' ? `
          // Milky acrylic on the front of the moulded guide. Light is
          // scattered through the entire section, including its return.
          float sheen=smoothstep(-.43,.55,ray.y);
          vec2 pitch=vec2(lampPoint.x+abs(lampPoint.z),lampPoint.y)*vec2(427.,794.);
          vec2 flute=sin(pitch)*(1.-smoothstep(vec2(1.2),vec2(5.),fwidth(pitch)));
          float micro=dot(flute,vec2(.022,.017))+.052*flute.x*flute.y;
          float stripLight=smoothstep(.34,.71,abs(sight.z));
          outgoingLight=.12*outgoingLight+vec3(.31,.326,.337)*(.83+.46*sheen+.43*stripLight)
            +forest*(.25+.31*f)+vec3(micro)+totalEmissiveRadiance;
        ` : kind === 'housing' ? `
          outgoingLight = outgoingLight*.25+forest*(.79+f*1.32)+vec3(.012,.052,.091)*pow(facing,7.);
          diffuseColor.a = min(.7, .20+.42*f);
          if(studio>.5){
            diffuseColor.a=.05+.413*f;
            outgoingLight=vec3(.012)+.19*softbox+.147*outgoingLight;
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
            float endPanel=smoothstep(.64,.866,abs(worldPoint.x))*(1.-smoothstep(.59,.86,abs(worldPoint.z)));
            outgoingLight=outgoingLight*pillar*(.728+.059*h)+softbox*(.135+wall*.178);
            outgoingLight*=1.-.14*endPanel*(1.-h);
            // Narrow parallel cards pick up the pressed character lines.
            float lobe=1.-smoothstep(.04,.135,abs(ray.y-.378));
            outgoingLight+=vec3(.237,.233,.229)*lobe*(.23+.77*wall);
            float shade=1.-smoothstep(.038,.153,abs(ray.y+.38));
            outgoingLight*=1.-.09*shade;
            float cowl=smoothstep(.9,1.08,worldPoint.y)*(1.-smoothstep(-1.98,-.86,worldPoint.x));
            vec3 n=transformDirectionByInverseViewMatrix(normal,viewMatrix);
            // Soften the hood return under the overhead flag. Slender
            // creases still pick up the side lights at grazing incidence.
            float horizontal=smoothstep(.43,.91,n.y);
            float forward=smoothstep(.62,1.,-n.x);
            float valance=1.-smoothstep(.42,.916,worldPoint.y);
            float viewFlag=1.-smoothstep(.09,.8,abs(sight.z));
            outgoingLight*=1.-cowl*(.354+.29*horizontal+.137*viewFlag-.115*strip);
            // A white overhead strip reflected along the raised channels.
            float lineHeight=.113*abs(ray.z)+.375+.08*ray.x;
            float sweep=1.-smoothstep(.029,.105,abs(ray.y-lineHeight));
            outgoingLight+=vec3(.14,.14,.129)*cowl*horizontal*sweep;
            float folds=1.-smoothstep(.005,.086,abs(abs(ray.z)-.243));
            outgoingLight+=vec3(.236,.234,.212)*cowl*horizontal*folds;
            // The white sweep returns diffuse light under the corners.
            // Keep the return proportional to the paint and baked occlusion.
            outgoingLight*=1.-(.147*forward+.043)*valance;
            outgoingLight+=diffuseColor.rgb*(.047+.117*forward)*valance;
            float line=1.-smoothstep(.013,.139,abs(ray.y+.062*abs(ray.z)-.332));
            outgoingLight+=vec3(.035,.036,.032)*line;
            vec3 scrim=vec3(1.12,1.10,1.07);
            outgoingLight+=scrim*.16*pow(1.-smoothstep(.027,.28,abs(ray.y-.135)),2.)*wall;
            outgoingLight*=1.-.19*smoothstep(.45,.82,-ray.y)*wall;
            float gradient=smoothstep(.46,.76,worldPoint.y)*(1.-smoothstep(.83,1.05,worldPoint.y));
            outgoingLight*=1.-.122*gradient*smoothstep(.66,.9,abs(worldPoint.z));
            // The overhanging handle and folded garnish shade the plate
            // recess. The downturned rear sill sees the dark floor.
            float aft=smoothstep(1.82,2.16,worldPoint.x);
            float down=smoothstep(.02,.64,-n.y);
            outgoingLight*=1.-aft*(.025+.56*down+.07*(1.-h));
            // The studio floor fills the rounded rear corners evenly.
            outgoingLight+=diffuseColor.rgb*.085*aft*valance*(1.-down);
            // Match the warm white and the exposure of the gallery photos.
            outgoingLight=outgoingLight*vec3(.80,.826,.80);

          }
          outgoingLight *= mix(vec3(.826,.83,.83),vec3(1.018,1.,.972),smoothstep(.18,.80,worldPoint.y));
        ` : kind === 'reflector' ? `
          // Polished reflector bowls see narrow bright bands separated
          // by the dark baffles surrounding each optical element.
          float bar=1.-smoothstep(.03,.147,abs(ray.y-.332));
          float shape=1.-smoothstep(.022,.139,abs(abs(ray.z)-.59));
          outgoingLight=outgoingLight*mix(.697,.225+.224*smoothstep(.11,.53,abs(sight.z)),studio)
            +forest*(.273+.98*f)+vec3(.038+.073*shape)
            +vec3(.84,.84,.86)*bar*(.45+shape*.85);
        ` : kind === 'marker' ? `
          // A smoked side marker returns light along its lateral axis.
          float side=smoothstep(.22,.67,abs(sight.z));
          outgoingLight=(outgoingLight*vec3(.31,.25,.137)+vec3(.23,.087,.028)*strip
            +vec3(.073,.018,.005))*(.046+.52*side)*(1.-.56*smoothstep(.43,.90,abs(sight.z)));
        ` : kind === 'indicator' ? `
          outgoingLight=.48*outgoingLight+vec3(.33,.085,.013)*(.34+strip);
        ` : kind === 'louver' ? `
          float polished=smoothstep(-.38,.68,ray.y);
          float glint=1.-smoothstep(.011,.09,abs(ray.y-.326));
          outgoingLight=.064*outgoingLight+vec3(.010+.021*polished)+.006*forest
                        +vec3(.029*glint);
        ` : kind === 'wing' || kind === 'frame' ? `
          // The broad left flag is reflected across the curve of the
          // chrome wing. Its rolled edge also sees the ceiling strip.
          float roll=1.-smoothstep(.051,.19,abs(ray.y-.446));
          float level=smoothstep(-.26,.35,ray.y);
          float card=smoothstep(-.24,.327,ray.z+.58*worldPoint.z);
          float key=1.-smoothstep(.043,.131,abs(ray.y-.21+.21*ray.z));
          float metal=${kind==='wing'?'.082+.25*card+.158*level+.74*key*card':'.10+.21*card+.176*level+.42*roll'};
          vec3 band=vec3(.982,.992,1.027)*metal;
          outgoingLight=mix(.57*outgoingLight+forest*(.53+.35*f),
                            band+.09*outgoingLight+.048*softbox,studio);
        ` : kind === 'blade' ? `
          float stripe=smoothstep(-.52,.56,ray.y);
          outgoingLight=.169*outgoingLight+forest*(.274+.271*f)+vec3(.049+.128*stripe);
        ` : kind === 'mirror' ? `
          float tilt=smoothstep(-.36,.76,ray.y);
          outgoingLight=mix(.45*forest+.17*outgoingLight,vec3(.216+.109*tilt)+(.21+.053*tilt)*cabin,studio);
        ` : kind === 'mirrorCap' ? `
          float card=smoothstep(.11,.176,ray.y)*(1.-smoothstep(.41,.71,ray.y));
          outgoingLight=.162*outgoingLight+.097*forest+vec3(.071*card);
        ` : kind === 'garnish' || kind === 'carpet' ? `
          float edge=pow(1.-facing,2.1);
          vec3 n=transformDirectionByInverseViewMatrix(normal,viewMatrix);
          float panel=smoothstep(-.57,.86,n.y+.18*n.x);
          float rim=smoothstep(.15,.81,ray.y);
          float fill=studio*(.36+.64*panel);
          vec3 black=vec3(.99,.982,1.03);
          ${kind==='garnish'?`
            outgoingLight*=.66;
            outgoingLight=outgoingLight/(vec3(1.)+outgoingLight*3.8);
            outgoingLight+=black*(.0038+.011*fill+.016*edge*(.26+rim));
          `:`
            outgoingLight*=.29;
            outgoingLight+=black*(.003+.004*fill+.005*edge);
            // The moving gate uncovers the load floor and side panels.
            // The flat floor already receives the overhead studio key.
            float reveal=gateLight*smoothstep(.63,1.41,worldPoint.x);
            outgoingLight+=black*reveal*(.0108*(1.-studio))*(.38+.62*panel);
          `}
          outgoingLight*=1.+grain*.091;
        ` : kind === 'cloth' ? `
          // Diffuse fill inside the cabin with the roof and trim fitted.
          float skyFill=(1.-smoothstep(.12,.58,abs(sight.z)))*studio;
          outgoingLight*=mix(.76,.299+skyFill*.162,assembled);
        ` : kind === 'enamel' ? `
          float edge=smoothstep(.22,.69,abs(sight.z));
          vec3 blue=vec3(.001,.016,.044);
          outgoingLight=blue+(.163+.337*edge)*outgoingLight+vec3(.064,.102,.17)*forest;
        ` : kind === 'plate' ? `
          outgoingLight=vec3(.027,.026,.025)+.107*outgoingLight;
        ` : kind === 'letter' ? `
          float rim=1.-smoothstep(.01,.081,abs(ray.y-.37));
          float wall=smoothstep(.09,.39,ray.y);
          outgoingLight=.181*outgoingLight+vec3(.021)+forest*(.24+.87*f)
            +vec3(.67)*rim+vec3(.134,.163,.182)*wall;
        ` : kind === 'chrome' ? `
          outgoingLight = outgoingLight*mix(.8,.435,studio) + forest*(.49+1.12*f) + vec3(.0025);
        ` : kind === 'matte' ? `
          outgoingLight*=.128+f*.30;
          outgoingLight+=vec3(.0025+.003*studio)*(.61+.45*f);
          // Slats and the condenser below the crash bar receive only
          // indirect light while the bumper is fitted.
          float duct=(1.-smoothstep(-2.07,-1.98,worldPoint.x))*
                     (1.-smoothstep(.407,.515,abs(worldPoint.z)))*
                     (1.-smoothstep(.584,.803,worldPoint.y));
          outgoingLight*=1.-assembled*duct*(.36+.427*smoothstep(-2.305,-2.113,worldPoint.x));
        ` : kind==='undercarriage' ? `
          float below = 1.-smoothstep(.27,.52,worldPoint.y);
          float center = 1.-smoothstep(.61,.81,abs(worldPoint.z));
          float cove = 1.-smoothstep(.32,.74,-eye.y);
          outgoingLight *= 1.-assembled*below*center*cove*.93;
        ` : kind==='cladding' ? `
          outgoingLight *= mix(.79,.55,studio);
          outgoingLight = outgoingLight/(vec3(1.)+outgoingLight*5.3);
          // Grained polypropylene scatters the white floor sweep upwards.
          float bounce=smoothstep(-.7,.6,ray.y);
          outgoingLight+=.0052*softbox+vec3(.0065+.0065*bounce)*studio;
        ` : kind==='rearLens'||kind==='reverseLens' ? `
          // The ribbed insert sits under a smooth, glossy outer lens.
          // Average the pitch at a distance to prevent shimmer on orbit.
          vec2 ribs = vec2(lampPoint.x-abs(lampPoint.z), lampPoint.y);
          vec2 phase = ribs * vec2(1380., 1610.);
          vec2 groove = sin(phase) * (1. - smoothstep(vec2(1.57),vec2(5.7),fwidth(phase)));
          float facet = .5 + .5*sin(1.86*groove.x + groove.y + ray.x*2.3);
          float rim = 1. - smoothstep(.015,.13,abs(ray.y-.32));
          ${kind==='rearLens'?`
            vec3 ruby=vec3(.13,.0036,.0023);
            float band=smoothstep(.14,.48,ray.y)*(1.-smoothstep(.51,.75,ray.y));
            float edge=1.-smoothstep(.0,.16,abs(ray.z-.39));
            outgoingLight = outgoingLight * vec3(.314,.086,.087) + ruby*(.061+.17*facet+.77*band);
            outgoingLight += forest*(.009+.24*f)+vec3(.113,.013,.009)*rim
              +vec3(.079,.008,.003)*edge*facet;
          `:`
            float glint = pow(facet, 5.)*(.21+rim);
            outgoingLight = outgoingLight*vec3(.71,.68,.66)*(.21+1.41*facet)
              + forest*(.45+1.3*f) + vec3(.003+1.16*glint);
          `}
        ` : kind==='redPrism' ? `
          // Corner-cube panels return saturated orange-red. A white
          // clearcoat over them would wash the colour out to pink.
          float cube=smoothstep(-.35,.72,ray.y);
          outgoingLight=.16*outgoingLight*vec3(1.,.42,.3)
            +vec3(.50,.026,.002)*(.24+.76*cube)*(.45+.55*facing)+vec3(.05,.012,.006)*f;
        ` : kind==='garnet' ? `
          outgoingLight*=vec3(.48,.114,.131);
          outgoingLight+=vec3(.172,.094,.083)*pow(smoothstep(.49,.81,ray.y),3.)*(.28+f);
        ` : kind==='rubber' ? `
          // The inboard sidewall sits in the shadow of the chassis.
          // Recover the tread detail as the wheel pulls away.
          float inner=1.-smoothstep(.67,.817,abs(worldPoint.z));
          outgoingLight *= (.631-.11*studio)*(1.+grain*.077)*(1.-.84*assembled*inner);
          outgoingLight += vec3(.0029+.0021*studio)*smoothstep(.06,.29,worldPoint.y);
        ` : kind==='steelRim' ? `
          // Gloss black enamel over the stamped crown. Keep the long
          // side strip narrow enough to read through the cover openings.
          float bank=1.-smoothstep(.028,.154,abs(ray.y-.371));
          float rimStrip=1.-smoothstep(.014,.049,abs(ray.y-.625));
          float highlight=bank*.079+rimStrip*.096;
          float light=mix(1.,smoothstep(.758,.845,abs(worldPoint.z)),assembled);
          outgoingLight=(outgoingLight*.392+forest*.032+vec3(highlight*light))*(.32+.68*light);
        ` : kind==='wheel' ? `
          float polish=smoothstep(.165,.349,ray.y)*(1.-smoothstep(.5,.8,ray.y));
          outgoingLight=outgoingLight*(.66+.14*f)+vec3(.166)*polish;
          outgoingLight+=vec3(.025+.048*studio)*smoothstep(-.84,.23,ray.y);
        ` : `
          outgoingLight *= (.631-.11*studio)*(1.+grain*.077);
          outgoingLight += vec3(.0029+.0021*studio)*smoothstep(.06,.29,worldPoint.y);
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
  panorama.userData.cabin={value:0}
  panorama.userData.assembled={value:1}
  panorama.userData.gateLight={value:0}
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
    studio(active:boolean,cabin=false){
      panorama.userData.cabin.value=cabin?1:0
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
    shadows(spread:number, intensity:number, hatch:number) {
      panorama.userData.gateLight.value = Math.sin(hatch * Math.PI / 2) * intensity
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
    const part:string = owner?.userData.component??''
    const headlight=/^(?:Reflector|Projector|Light guide) /.test(part)
    const rearLamp=/^(?:Gate|Tail) light /.test(part)
    const letter=part==='Liftgate'&&name==='Chrome'
    const plate=(part==='Liftgate'||part==='Front plate bracket')&&['Liner','Blackout'].includes(name)
    const signal=part.startsWith('Reflector ')
    const lampCase=part.startsWith('LED headlight ')
    const blade=part==='Grille'&&name==='Chrome'
    const steelRim=name==='Wheel Black' && part.startsWith('Steel wheel ')
    const key=[name,source.vertexColors,rim,steelRim,headlight,rearLamp,letter,plate,signal,lampCase,blade].join('-')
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
    }else if(name==='Ceramic'||name==='Reveal'){
      surface(m,name==='Ceramic'?'ceramic':'reveal',panorama)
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
      surface(m,name==='Cover lens'?'housing':name==='Windshield'?'windshield':'glass',panorama)
    }else if(name==='Lamp lens'){
      surface(m,'projector',panorama)
      m.roughness=.062
      m.metalness=.04
    } else if (['Chrome','Reflector','Prism','Machined','Smoked chrome','Alloy','Optic'].includes(name)){
      m.envMapIntensity = 1.19
      m.roughness = Math.min(m.roughness,.195)
      surface(m,'chrome',panorama)
    } else if (steelRim) {
      m.clearcoat = .53
      m.clearcoatRoughness = .19
      m.roughness = .31
      m.envMapIntensity = .26
      surface(m,'steelRim',panorama)
    } else if (name==='Wheel Black') {
      // Enamel inside the barrel sees the wheel well and suspension.
      m.roughness = .58
      m.envMapIntensity = .12
      surface(m,'undercarriage',panorama)
    } else if (['Tire','Tire flank','Tread','Molded rubber'].includes(name)) {
      m.roughness = .66
      surface(m,'rubber',panorama)
    } else if(['Blue','Ruby','Red lens','Gloss','Amber','Handle','Grip'].includes(name)){
      m.envMapIntensity=['Red lens','Ruby','Gloss'].includes(name)?.47:.91
      m.clearcoat = .93
      m.clearcoatRoughness = .12
    }
    if(['Cast','Steel','Gunmetal','Brushed'].includes(name))surface(m,'undercarriage',panorama)
    if(['Trim','Satin','Gloss'].includes(name))surface(m,'cladding',panorama)
    if(m.name==='Gloss')m.clearcoat=.23
    if(['Upholstery','Headliner','Leather','Stitch','Thread'].includes(name))surface(m,'cloth',panorama)
    if(headlight&&['Chrome','Reflector','Prism','Machined','Smoked chrome','Optic','Brushed','Alloy'].includes(name))surface(m,'reflector',panorama)
    if(headlight&&name==='DRL')surface(m,'lightPipe',panorama)
    if(lampCase&&['Polymer','Liner','Satin','Trim','Gloss'].includes(name))surface(m,'lampCase',panorama)
    if(signal&&name==='Prism'){
      m.transparent=true
      m.opacity=.61
      m.depthWrite=false
      m.forceSinglePass=true
    }
    if(headlight&&['Amber','Copper'].includes(name))surface(m,signal?'indicator':'marker',panorama)
    if(blade)surface(m,'blade',panorama)
    if(name==='Weatherstrip'||name==='Garnish')surface(m,'garnish',panorama)
    if(name==='Load liner'||name==='Cargo carpet')surface(m,'carpet',panorama)
    if(name==='Wing chrome')surface(m,'wing',panorama)
    if(name==='Frame chrome')surface(m,'frame',panorama)
    if(name==='Louver edge')surface(m,'louver',panorama)
    if(name==='Mirror glass')surface(m,'mirror',panorama)
    if(name==='Mirror cap')surface(m,'mirrorCap',panorama)
    if(name==='Blue')surface(m,'enamel',panorama)
    if(name==='Heater'){
      m.transparent=true
      m.opacity=.34
      m.depthWrite=false
      m.forceSinglePass=true
    }
    if(plate)surface(m,'plate',panorama)
    if(letter)surface(m,'letter',panorama)
    if(m.name==='Trim'){m.roughness=.63;m.metalness=.04}
    if(['Trim','Satin','Steel','Gunmetal','Brushed','Cast','Upholstery','Headliner'].includes(m.name))m.envMapIntensity=.65
    if(m.name==='Ruby'||m.name==='Red lens'){m.clearcoat=.68;m.clearcoatRoughness=.074;surface(m,rearLamp?'rearLens':'garnet',panorama)}
    if(name==='Red prism')surface(m,'redPrism',panorama)
    if(rearLamp&&['Reflector','Prism','Machined','Chrome','Brushed'].includes(name))surface(m,'reverseLens',panorama)
    if(cabinFinish[name]){
      surface(m,'interior',panorama)
      if(name==='Piano black'){m.clearcoat=.74;m.clearcoatRoughness=.16}
    }
    materials.set(key,m)
    object.material=m
  })
  for(const m of original) m.dispose()
  function apply(prefs:Finish){
    for (const m of materials.values()){
      const color=finishes[prefs.paint]
      if(m.name==='Crystal White Pearl'||m.name==='Handle'||m.name==='Grip'){
        m.color.set(color)
        m.metalness = prefs.paint==='Crystal White Pearl'?.144:.548
        if(m.name==='Handle')m.color.multiplyScalar(.73)
        if(m.name==='Grip')m.color.multiplyScalar(.87)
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
      if(m.name==='DRL')m.emissiveIntensity=prefs.lamps?2.8:.018
      if(m.name==='Lamp')m.emissiveIntensity=prefs.lamps?3.3:0
      if(m.name==='Stop')m.emissiveIntensity=prefs.lamps?1.9:.022
    }
  }
  apply(settings)
  return apply
}
