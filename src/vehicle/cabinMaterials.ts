// Small-scale texture stays attached to the moving seat, armrest or door.
// Use one shader program for the finish family. Per-material uniforms pick
// a response and the shared camera uniform controls studio fill.
export const cabinFinish: Record<string, number> = {
  'Dash grain': 1,
  'Dash pad': 2,
  'Wheel skin': 3,
  'Carbon trim': 4,
  'Piano black': 5,
  Instrument: 6,
  'Vent black': 7,
  'Interior silver': 8,
  'LCD blue': 9,
  'LCD tile': 9,
  'LCD black': 9,
  'LCD white': 10,
  'Printed ink': 10,
  Paper: 10,
  'Warning stripe': 10,
  'Tell-tale': 10,
  Hazard: 11,
  'Seat binding': 12,
  'Woven cloth': 13,
  'Door fabric': 14,
  'Roof felt': 15,
  Headliner: 15,
  Carpet: 16,
  'Seat cloth': 17,
  'Hood blanket': 18,
  'Engine polymer': 19,
  'Duct resin': 20,
  'Cover ribs': 21,
  'Padded cloth': 22,
  'Parcel fabric': 23,
  'Key surround': 24,
  'Tray lining': 25,
  'Upper quarter trim': 26,
}

export const cabinResponse = /* glsl */ `
  vec3 n=transformDirectionByInverseViewMatrix(normal,viewMatrix);
  vec3 vw=abs(normalize(cross(dFdx(localPoint),dFdy(localPoint))));
  vec2 weave=vw.x>max(vw.y,vw.z)?localPoint.zy:
             (vw.y>vw.z?localPoint.xz:localPoint.xy);
  float tilt=smoothstep(-.81,.91,n.y+.1*n.x+.28*n.z);
  float lobe=smoothstep(.14,.57,ray.y)*(1.-smoothstep(.74,.96,ray.y));
  float lip=pow(1.-facing,2.5);
  float daylight=.23+.77*smoothstep(.52,1.3,worldPoint.y);
  float fill=mix(.42+.58*daylight,.75+.25*daylight,cabin);
  vec3 seed=fract(floor(localPoint*1582.)*vec3(.1031,.1030,.0973));
  seed+=dot(seed,seed.zyx+33.33);
  float pores=fract((seed.x+seed.y)*seed.z)-.5;
  float speckle=mix(pores,grain,smoothstep(.0006,.0027,length(fwidth(localPoint))));
  if(finishCode<4.5){
    float ridge=finishCode==3.?1.3:.65;
    vec3 albedo=diffuseColor.rgb;
    float stripLit=smoothstep(.07,.65,ray.y);
    outgoingLight=(.41*outgoingLight+.32*albedo+vec3(.004))*fill;
    float aperture=smoothstep(.74,1.1,worldPoint.y);
    // The raised door rail and upper dashboard receive oblique light
    // from the open window. The footwells stay in the shadow of the dash.
    if(finishCode==1.)outgoingLight*=mix(1.,.78+.22*aperture,cabin);
    if(finishCode==2.){
      float brow=1.-smoothstep(.016,.21,abs(ray.y-.386+.24*ray.z));
      outgoingLight+=albedo*(.47+1.02*tilt)*fill+(.021*lip+.051*brow)*cabin;
      outgoingLight*=1.-.175*abs(n.z)*cabin;
    }else if(finishCode==3.){
      float high=smoothstep(.87,1.16,worldPoint.y);
      float glint=pow(1.-smoothstep(.0,.66,abs(ray.y-.53)),2.);
      outgoingLight+=albedo*.51*fill+vec3(.004+.102*lip+.082*glint*high)*(.48+.67*stripLit)*fill;
      outgoingLight+=vec3(.033*tilt*tilt*high*high);
      outgoingLight*=mix(1.,.69+.38*pow(tilt,9.)+.51*lip,cabin);
    }else if(finishCode==4.){
      vec2 phase=vec2(weave.x+weave.y,weave.x-weave.y)*2490.;
      vec2 twill=sin(phase)*(1.-smoothstep(vec2(1.4),vec2(4.),fwidth(phase)));
      outgoingLight*=1.+.27*twill.x*twill.y;
      outgoingLight+=.021*softbox+vec3(.012)*stripLit;
    }
    if(finishCode==1.)outgoingLight+=vec3(.003+.039*lip+.012*tilt*tilt)*fill;
    outgoingLight*=(1.+speckle*.29*ridge);
  }else if(finishCode<7.5){
    float polished=1.-step(5.5,finishCode);
    float shade=finishCode==7.?.22:.45;
    outgoingLight=shade*(.31*outgoingLight+.54*diffuseColor.rgb)*fill
      +vec3(.004+.0042*tilt+.0051*lip)*fill;
    float across=1.-smoothstep(.01,.16,abs(ray.y-.018+.34*ray.z));
    outgoingLight+=polished*(softbox*(.016+.158*f)+.009*strip+.003+.021*cabin*across);
    outgoingLight+=cabin*vec3(.0039+.009*tilt)*fill;
  }else if(finishCode==8.){
    float roll=smoothstep(-.85,.5,ray.y);
    outgoingLight=.76*fill*(.44*outgoingLight+.021+.21*softbox+
      vec3(.18*roll+.127*lip+.26*lobe+.09*strip));
    // Upward faces on the console sit in the shadow of the roof.
    outgoingLight*=1.-.36*max(0.,n.y);
  }else if(finishCode==9.){
    // Backlighting under a slightly reflective cover, with a grazing
    // highlight that moves independently of the illuminated lettering.
    float oblique=smoothstep(.18,.63,abs(sight.z));
    float glare=oblique*(.08+.74*(1.-smoothstep(.012,.19,abs(ray.y-.32))));
    float wash=oblique*(.027+.089*(1.-smoothstep(.01,.21,abs(ray.y+.34*ray.z-.09))));
    // Intersect the reflected sightline with the side window. The
    // glass picks up its bright upper edge when viewed across the car.
    float windowDepth=(.741-sign(r.z)*worldPoint.z)/max(abs(r.z),.001);
    vec3 windowHit=worldPoint+r*windowDepth;
    float inWindow=smoothstep(1.047,1.24,windowHit.y)*(1.-smoothstep(1.37,1.66,windowHit.y));
    float sideSky=oblique*inWindow*(1.-smoothstep(.52,1.32,abs(windowHit.x)));
    float faceFill=.006+.005*smoothstep(.1,.46,ray.y)+wash*(.65-.24*ray.x);
    // The key is on the driver's side. Its reflection brightens the
    // oblique passenger view while preserving the backlight head-on.
    float keySide=smoothstep(.06,.54,r.z);
    faceFill+=cabin*(.14*sideSky+.047*oblique)*(.075+.925*keySide);
    faceFill+=.011*cabin*(1.-smoothstep(.01,.3,abs(ray.y+.33*ray.z+.098)));
    outgoingLight=.048*outgoingLight+1.23*totalEmissiveRadiance+
      .85*diffuseColor.rgb+faceFill+softbox*(.013+.48*glare);
  }else if(finishCode==10.){
    outgoingLight=.65*diffuseColor.rgb+.87*totalEmissiveRadiance+.134*outgoingLight;
  }else if(finishCode==11.){
    outgoingLight=.43*outgoingLight+.44*diffuseColor.rgb+.014*softbox;
  }else if(finishCode<15.5||finishCode==17.||finishCode==22.){
    float soft=finishCode==12.?.48:.67;
    float fibres=finishCode==13.?1.:.14;
    vec2 phase=mat2(.96,.28,-.28,.96)*weave*1620.;
    vec2 yarn=cos(phase)*(1.-smoothstep(vec2(1.42),vec2(4.5),fwidth(phase)));
    float fine=1.-smoothstep(1.,3.6,max(fwidth(phase.x),fwidth(phase.y)));
    float thread=yarn.x*yarn.y-.29*cos(phase.x+phase.y)*fine*
        (1.-smoothstep(1.42,4.5,fwidth(phase.x+phase.y)));
    // Light from the windshield falls across the forward cushions.
    // The high backrests stay shaded under the roof.
    float frontal=1.-smoothstep(.23,.91,abs(cameraPosition.z));
    float skylight=frontal*(1.-smoothstep(.77,1.02,worldPoint.y));
    // Broad doorside source vs overhead ambient. The shoulder wings
    // naturally shadow the inset behind their raised outside edge.
    float crossLight=max(0.,dot(n,normalize(vec3(-.74,.33,-.54))));
    float edgeLit=(.045+.069*crossLight)*cabin;
    float light=mix(.23+.055*studio,.293+.33*skylight,cabin)*mix(.73,1.,tilt);
    if(finishCode==13.||finishCode==17.) {
      float back=smoothstep(.746,1.016,worldPoint.y)*(1.-smoothstep(1.156,1.31,worldPoint.y));
      float nearSeat=1.-smoothstep(.43,1.01,length(cameraPosition-worldPoint));
      float side=1.-frontal;
      float windowLight=side*cabin*(.139*back+.072*nearSeat-.102*max(n.y,0.)+.028);
      light+=windowLight+edgeLit*.42;
      if(finishCode==17.)light*=.94+.2*crossLight;
      // The open front door lights the near side of the reclined seat.
      float window=smoothstep(.42,.96,n.y)*smoothstep(.28,.85,n.z);
      light+=side*cabin*nearSeat*window*.317;
    }
    // The exterior camera sees the shaded cabin through the glazing.
    float throughGlass=(1.-cabin)*assembled*smoothstep(2.55,5.,length(cameraPosition.xz));
    float front=1.-smoothstep(-.93,.15,sight.x);
    light*=1.-throughGlass*(.32+.44*front);
    // Diffuse skylight entering above the parcel shade. Position
    // and surface normal keep the light on the rear head restraints
    // as the viewer orbits or either backrest folds.
    float liftFill=gateLight*smoothstep(.48,.98,worldPoint.x)*
        smoothstep(1.04,1.26,worldPoint.y)*(.35+.65*max(0.,n.x));
    light+=(.11-.042*studio)*liftFill;
    if(finishCode==13.||finishCode==17.){
      float head=1.-smoothstep(.79,1.32,worldPoint.y);
      float window=smoothstep(.65,.92,abs(sight.z))*smoothstep(.44,.84,sight.y);
      light+=cabin*window*head*(.123+.124*tilt);
    }
    if(finishCode==14.)light*=.70+.24*tilt;
    if(finishCode==22.)light=.235+.236*cabin;
    if(finishCode==15.)light=(.32+.70*cabin)*(1.-.64*throughGlass);
    if(finishCode==12.)light=.42+.2*cabin;
    vec3 nap=(soft*outgoingLight+.18*diffuseColor.rgb)*light;
    if(finishCode==15.)nap+=vec3(.032*cabin)*(.5+.6*tilt);
    if(finishCode==13.||finishCode==17.){
      float edge=1.-smoothstep(.07,.61,facing);
      nap+=vec3(.017+.089*edge)*edge*cabin;
    }
    // Softbox fill on the padded hinge lid, including the return
    // around the recessed latch. The lit edge tracks the moving part.
    if(finishCode==22.)nap+=vec3(.197,.195,.193)*cabin*(1.-smoothstep(.08,.93,n.y));
    if(finishCode==13.||finishCode==17.)nap+=.0105*diffuseColor.rgb*liftFill;
    nap+=lip*(.022+.014*tilt)*fill;
    outgoingLight=nap*(1.+.58*fibres*thread+.23*speckle);
  }else if(finishCode==23.){
    // A woven shade hangs from its roller above the luggage floor.
    float wash=gateLight*(.68+.32*dot(normalize(vec3(.79,.53,-.22)),n));
    float crease=1.-smoothstep(1.085,1.19,worldPoint.y);
    outgoingLight=(.32*outgoingLight+.42*diffuseColor.rgb+
      vec3(.002+wash*(.013+.005*crease)+.008*lip))*(1.+speckle*.36);
  }else if(finishCode==24.){
    outgoingLight=.26*outgoingLight+vec3(.009+.032*tilt+.037*lip)*fill+.035*softbox;
  }else if(finishCode==25.){
    outgoingLight=.43*outgoingLight+vec3(.011+.012*tilt+.036*lip)*fill+.022*softbox;
    outgoingLight*=1.+.24*speckle;
  }else if(finishCode==26.){
    // Indirect fill on the pale moulding inside the hatch seal.
    // The header faces down and sits in the raised gate's shadow.
    float overhead=smoothstep(1.465,1.587,worldPoint.y);
    float rimLight=gateLight*(.38+.62*max(0.,n.x))*(1.-.84*overhead);
    outgoingLight=(.18*outgoingLight+(.09+.81*rimLight)*diffuseColor.rgb+
      .007*softbox)*(1.+.096*speckle);
  }else if(finishCode==16.){
    outgoingLight=(.063*outgoingLight+.007+.0035*tilt+.0032*cabin)*(.75+.63*daylight)*(1.+.16*speckle);
  }else if(finishCode==19.||finishCode==20.||finishCode==21.){
    float rib=step(20.5,finishCode);
    float resin=finishCode==20.?1.:0.;
    vec2 phase=mat2(.62,.784,-.784,.62)*weave*2940.;
    vec2 ribs=sin(phase)*(1.-smoothstep(vec2(1.42),vec2(4.),fwidth(phase)));
    vec3 sheen=softbox*(.005+.048*lip+.019*(1.-abs(n.y))+.021*rib);
    float fillTop=.54+.49*tilt;
    outgoingLight=(.24+.089*rib)*outgoingLight+(.23+.031*rib)*diffuseColor.rgb;
    outgoingLight=(outgoingLight+.0017+sheen*.76)*fillTop*(1.-.075*resin);
    outgoingLight+=studio*(.011+.129*lip+.016*tilt)*(.115+.66*softbox)*(.86-.55*rib);
    outgoingLight*=(1.+.23*speckle+.15*ribs.x*ribs.y);
  }else{
    outgoingLight=(.115*outgoingLight+.003+.017*tilt)*(1.+.21*speckle);
  }
`
