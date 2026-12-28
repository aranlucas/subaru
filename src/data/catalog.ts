/** US-market 2020 Forester. All manual page numbers below are printed numbers.
 * The digital owner's manual has four leaves preceding the running page number.
 * Intervals come from the separate US warranty booklet, pages 27–29. */
export const manual = (page=447) =>
  'https://cdn.subarunet.com/stis/doc/ownerManual/MSA5M2002A_STIS-opt.pdf#page=' + (page + 4)
export const booklet = (page=28) =>
  'https://cdn.subarunet.com/stis/doc/warrantyBooklet/2020_war_and_maint__020720.pdf#page=' + page
export const specifications = 'https://www.subaru.com/content/dam/subaru/downloads/pdf/brochures/2020/2020_Forester_Brochure.pdf#page=9'

export const systems = {
  engine: 'Engine',
  wheels: 'Wheels & tires',
  brakes: 'Brakes',
  suspension: 'Suspension',
  electrical: 'Electrical',
  drivetrain: 'Drivetrain',
  cooling: 'Cooling',
  filters: 'Filters & wipers',
  body: 'Bumpers & trim',
}
export type System = keyof typeof systems
export const systemIds=Object.keys(systems) as System[]
export const conditions = {
  short: 'Repeated short trips',
  cold: 'Extreme cold',
  towing: 'Repeated trailer towing',
  mountain: 'High humidity or mountain driving',
  salt: 'Road salt or corrosive materials',
  rough: 'Rough or muddy roads',
  coast: 'Coastal driving',
  dust: 'Very dusty conditions',
}
export type Condition = keyof typeof conditions
export const actions = ['Replaced','Inspected','Rotated','Repaired','Serviced','Topped up','Installed','Balanced','Aligned'] as const
export type Action = typeof actions[number]
export type Rule = {
  action: 'Replace'|'Inspect'|'Rotate'
  miles: number
  months?: number
  first?: [number, number]
  milestone?: boolean
  conditions?: Condition[]
  severe?: Omit<Rule,'conditions'|'severe'>
}
type Part = {
  system: System
  name: string
  rule?: Rule
  page: number
  note: string
  shop: string
  special?: string
  also?: string
}

const inspect = (months:number):Rule=>({ action:'Inspect',miles:months*1000, months })
const replace = (months:number):Rule=>({ action:'Replace',miles:months*1000, months })
const oil:Rule={...replace(6),conditions:['short','cold','towing'],severe:replace(3)}
const brakes:Rule={...inspect(12),conditions:['salt','rough','towing'],severe:inspect(6)}
const wear:Rule={...inspect(12),conditions:['cold','salt','towing'],severe:inspect(6)}
const suspension:Rule={...inspect(12),conditions:['cold','towing'],severe:inspect(6)}
const differential:Rule={...inspect(30),conditions:['towing'],severe:replace(15)}

export const parts = {
  oil: {system:'engine',name:'Engine oil',page:456,rule:oil,
    note:'Subaru specifies 0W-20 synthetic oil. The reference quantity with a new filter is 4.4 US qt. Check the dipstick for the actual level.',
    shop:'Check the date, mileage and oil grade on the invoice. A top-up does not count as an oil change.',also:'motor oil lubricant 0w20'},
  oilFilter: {system:'engine',name:'Oil filter',page:457,rule:oil,
    note:'The spin-on filter sits at the top of the engine. Its maintenance interval matches the oil change.',
    shop:'Look for a filter on the invoice before paying for a separate filter service.',also:'engine oil filter'},
  plugs: {system:'engine',name:'Spark plugs',page:462,rule:replace(60),
    note:'The 2.5L BOXER has four spark plugs. The US manual lists NGK DILKAR7Q8 on page 498.',
    shop:'Ask which plugs are included and whether a diagnostic code prompted an early replacement.',also:'ignition tune up'},
  belt: {system:'engine',name:'Drive belt',page:462,rule:inspect(30),
    note:'The external accessory belt drives engine accessories. The FB25 uses a timing chain. The booklet’s timing-belt replacement row applies to the WRX STI.',
    shop:'Ask to see belt damage or a tensioner fault before authorizing replacement.',also:'accessory serpentine timing chain'},
  fuelLines: {system:'engine',name:'Fuel lines & connections',page:449,
    rule:{...inspect(30),conditions:['coast','salt'],severe:inspect(6)},
    note:'Includes fuel system connections from the tank to the engine. The booklet calls for an inspection.',
    shop:'Ask the shop to identify the exact leaking or damaged connection.',also:'fuel system injectors gas tank'},
  fuelFilter: {system:'engine',name:'Fuel filter',page:449,rule:{...replace(72),milestone:true},
    note:'The US chart marks a replacement at 72,000 mi or 72 months. The filter is associated with the in-tank fuel module.',
    shop:'Verify the fuel-filter line separately from a proposed injector cleaning.',
    special:'The booklet notes that extreme heat or cold can require earlier filter service.'},

  tires: {system:'wheels',name:'Tires',page:471,rule:{action:'Rotate',miles:6000,months:6},
    note:'Michelin CrossClimate2 · 17-inch wheels. The factory reference size is 225/60R17. Verify the sidewall. These directional tires rotate front to rear on the same side. Check the sidewall arrows and the driver-door pressure label.',
    shop:'Ask for tread-depth readings at all four corners and a description of uneven wear. Keep rotation dates separate from tire purchases.',
    also:'Michelin CrossClimate2 225/60R17 tire rotation tread'},
  wheels: {system:'wheels',name:'Wheels & covers',page:472,
    note:'The 17-inch wheels have five lug nuts. The exterior reference shows steel wheels with silver covers. The optional alloy wheels have six split spokes.',
    shop:'Ask which wheel is bent, cracked or out of balance and how the shop verified it.',also:'rim wheel alignment balance lug nuts'},
  bearing: {system:'wheels',name:'Wheel bearings',page:449,rule:inspect(60),
    note:'The hub and bearing connect the wheel to the suspension upright.',
    shop:'Ask which corner has play or noise and how it was isolated from tire noise.',also:'hub'},

  brakeCheck: {system:'brakes',name:'Brake inspection',page:465,rule:brakes,
    note:'An inspection or a pad or rotor replacement restarts this reminder. Each axle and the brake fluid have separate records.',
    shop:'Ask for the measured friction material on the inner and outer pads and the thickness of each disc before agreeing to parts.'},
  frontPads: {system:'brakes',name:'Front brake pads',page:465,rule:wear,
    note:'Friction material on the inner and outer pads wears with use. The interval is for inspection.',
    shop:'Ask for the thinnest inner and outer pad measurements on each front wheel. Compare with the manual on page 500.'},
  rearPads: {system:'brakes',name:'Rear brake pads',page:465,rule:wear,
    note:'The rear brakes work with the electronic parking brake. Track the rear axle separately.',
    shop:'Ask for measurements of both rear pads at each wheel and the reason for replacing them now.'},
  frontRotors: {system:'brakes',name:'Front brake rotors',page:500,rule:wear,
    note:'The 17-inch Base and Premium configuration has ventilated 11.6-inch front discs.',
    shop:'Request measured thickness, the disc’s service limit and any runout measurement.',also:'front discs'},
  rearRotors: {system:'brakes',name:'Rear brake rotors',page:500,rule:wear,
    note:'The rear ventilated discs measure 11.2 inches across. Replacement depends on their condition.',
    shop:'Ask for thickness, the applicable service limit and evidence of damage on each rear disc.',also:'rear discs'},
  brakeFluid: {system:'brakes',name:'Brake fluid',page:463,
    rule:{...replace(30),conditions:['mountain'],severe:replace(15)},
    note:'The US manual lists DOT 3 or DOT 4. A level check or refill is different from a fluid replacement.',
    shop:'Check when the fluid was last replaced and whether the quote covers the whole system.',also:'flush hydraulic'},
  lines: {system:'brakes',name:'Brake lines & hoses',page:449,rule:brakes,
    note:'The booklet includes line condition and service brake operation in the inspection.',
    shop:'Ask the technician to point out any corrosion, cracks or leaks.',also:'brake inspection'},
  calipers: {system:'brakes',name:'Brake calipers',page:465,
    note:'Calipers press the pads against the discs. Replacement is based on diagnosis.',
    shop:'Ask whether a piston, seal or guide pin is faulty and which side is affected.'},
  parkingBrake: {system:'brakes',name:'Parking brake',page:449,rule:brakes,
    note:'The electronic parking brake acts at the rear wheels. Subaru schedules a check of its operation.',
    shop:'Ask for the fault code or test result if an actuator replacement is recommended.',also:'epb'},

  struts: {system:'suspension',name:'Struts & shocks',page:449,rule:suspension,
    note:'MacPherson struts locate the front wheels. Rear dampers work with the double-wishbone suspension.',
    shop:'Ask which corner has leakage or lost damping, and whether alignment is included.',also:'damper'},
  springs: {system:'suspension',name:'Coil springs',page:449,rule:suspension,
    note:'Coil springs support the vehicle at all four corners.',
    shop:'Ask to see a broken coil or the measured difference in ride height.'},
  controlArms: {system:'suspension',name:'Control arms & joints',page:449,rule:suspension,
    note:'Front lower arms and rear upper and lower links locate the wheel carriers.',
    shop:'Ask which bushing or joint has excess movement and whether it can be serviced separately.',also:'wishbone ball joints bushings links'},
  steering: {system:'suspension',name:'Steering & tie rods',page:449,rule:suspension,
    note:'The electric rack steers the front wheels through inner and outer tie rods.',
    shop:'Ask the technician to show the play and identify the affected joint.',also:'rack pinion'},

  battery: {system:'electrical',name:'12V battery',page:479,
    note:'The original specification is Q-85. The battery supports the Forester’s automatic stop-start system.',
    shop:'Ask for the measured battery health or load-test report and the replacement battery specification.',also:'starter charging'},
  alternator: {system:'electrical',name:'Alternator',page:455,
    note:'The belt-driven alternator powers electrical loads and charges the battery.',
    shop:'Ask for the charging-system test and battery test results.'},
  headlights: {system:'electrical',name:'LED headlights',page:483,
    note:'The front combination lamps include a projector, running-light guide, turn signal and side reflector.',
    shop:'Confirm the affected side and which module, connector or assembly failed.',also:'lamp headlamps bulbs lights drl'},
  tailLights: {system:'electrical',name:'Tail lights',page:485,
    note:'The outer lamp stays with the quarter panel. The inner portion travels with the liftgate.',
    shop:'Check whether the estimate is for a replaceable bulb or the entire lamp.',also:'rear turn bulbs reverse taillight brake lights'},
  fuses: {system:'electrical',name:'Fuses & relays',page:480,
    note:'The main fuse box is in the engine compartment. The cabin fuse panel is below the dash.',
    shop:'A repeated fuse failure warrants diagnosing the circuit.'},

  cvt: {system:'drivetrain',name:'CVT fluid',page:462,
    rule:{...inspect(30),first:[36000,36],conditions:['towing'],severe:{action:'Replace',miles:24855}},
    note:'The US chart marks CVT fluid inspections at 36k, 66k, 96k and 126k miles or the matching months. Repeated towing has a separate replacement rule.',
    shop:'Ask which service condition or test supports a fluid change. Get the fluid specification and method in writing.',also:'transmission Lineartronic'},
  frontDiff: {system:'drivetrain',name:'Front differential oil',page:463,rule:differential,
    note:'The front differential has a separate gear-oil supply from the CVT.',
    shop:'Ask whether the estimate includes front gear oil, rear gear oil or both.',also:'gear fluid'},
  rearDiff: {system:'drivetrain',name:'Rear differential oil',page:463,rule:differential,
    note:'The rear differential drives the rear half-shafts. Record its gear oil separately.',
    shop:'Ask for the oil condition or leak finding and compare it with your last service.',also:'gear fluid'},
  driveshaft: {system:'drivetrain',name:'Driveshaft',page:449,
    note:'The propeller shaft transmits torque from the transmission to the rear differential. CV axles connect the differentials to the wheels.',
    shop:'Ask which joint or support bearing is faulty and whether the estimate covers the complete driveshaft.',also:'propeller shaft prop shaft center support'},
  axles: {system:'drivetrain',name:'CV axles & boots',page:449,rule:wear,
    note:'Rubber boots retain lubricant around each constant-velocity joint.',
    shop:'Ask to see the affected boot, grease leak or damaged joint.',also:'halfshaft joint driveshaft'},

  coolant: {system:'cooling',name:'Engine coolant',page:459,
    rule:{...replace(72),miles:75000,first:[137500,132]},
    note:'Original Subaru Super Coolant has an initial interval of 11 years or 137,500 mi. After replacement, use 6 years or 75,000 mi.',
    shop:'Check for an earlier coolant replacement and ask which coolant the estimate includes.',also:'antifreeze flush'},
  radiator: {system:'cooling',name:'Radiator & fans',page:459,rule:inspect(30),
    note:'Inspect the cooling system, fan operation and connections. The inspection interval does not set a radiator replacement date.',
    shop:'Ask for the leak location or fan test result.'},
  hoses: {system:'cooling',name:'Coolant hoses',page:459,rule:inspect(30),
    note:'The upper and lower hoses connect the engine to the radiator.',
    shop:'Ask which connection leaks or which hose shows cracking or swelling.'},

  airFilter: {system:'filters',name:'Engine air filter',page:460,rule:replace(30),
    note:'The pleated air cleaner element is in the intake box on the passenger side of the engine compartment.',
    shop:'Ask to see the current element and compare the date and mileage with its last replacement.',
    special:'Inspect more often in very dusty conditions.',also:'intake air cleaner'},
  cabinFilter: {system:'filters',name:'Cabin air filter',page:269,rule:replace(12),
    note:'This filter cleans incoming ventilation air and sits behind the glove box.',
    shop:'Check that the quoted filter is the cabin filter. The engine air filter follows a different schedule.',
    special:'Very dusty conditions can require more frequent checks.',also:'HVAC AC pollen'},
  wipers: {system:'filters',name:'Front wiper blades',page:475,
    note:'The front blades clear the windshield in front of the driver and the EyeSight cameras.',
    shop:'Check for streaks and torn rubber. Ask whether the quote covers one blade or both.',also:'windshield'},
  rearWiper: {system:'filters',name:'Rear wiper blade',page:477,
    note:'The liftgate carries its own wiper arm and blade.',
    shop:'Confirm which blade is worn before authorizing a set.'},
  frontBumper: {system:'body',name:'Front bumper',page:429,
    note:'The painted cover surrounds the upper grille, lower air inlet and both corner inserts. Behind it are the absorber, reinforcement and mounting points. The manual shows the front towing hook cover.',
    shop:'Ask which pieces need work. A quote can separate paint, clips, inserts and the reinforcement.',also:'fascia grille grill impact beam absorber trim front plate bracket cover'},
  rearBumper: {system:'body',name:'Rear bumper',page:430,
    note:'The cover wraps around both rear quarters below the tail lamps. The step pad, reflectors and lower valance travel with it. See the manual for the rear towing hook access point.',
    shop:'Ask for a photo of the damage behind the cover if the quote includes an absorber or reinforcement.',also:'rear fascia step pad valance reflectors reinforcement rear bumper cover trunk sill'},
  washer: {system:'filters',name:'Washer fluid',page:473,
    note:'The washer reservoir feeds the front and rear glass.',
    shop:'Check whether a refill was already included in the visit.'},
} satisfies Record<string,Part>

export type PartId=keyof typeof parts
export const partIds=Object.keys(parts) as PartId[]
export const partInfo = (id: PartId):Part => parts[id]
export const partsOf = (system:System) => partIds.filter(id=>parts[id].system===system)
export const findParts=(search:string) => {
  const query=search.toLowerCase().trim().split(/\s+/)
  return partIds.filter(id=>{
    const {name,system,also}=partInfo(id)
    const label=(name+' '+systems[system]+' '+(also??'')).toLowerCase()
    return query.every(term=>label.includes(term))
  })
}
export const defaultAction = (part:PartId):Action => {
  if(part==='washer')return 'Topped up'
  if(['frontPads','rearPads','frontRotors','rearRotors'].includes(part))return 'Replaced'
  const type=partInfo(part).rule?.action
  return type==='Inspect'?'Inspected':type==='Rotate'?'Rotated':'Replaced'
}

