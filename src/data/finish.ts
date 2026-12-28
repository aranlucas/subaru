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
  rails?: boolean
  wheelDesign?: 'Covers' | 'Alloy'
  lamps: boolean
  tint: number
  wheels: 'Silver' | 'Graphite' | 'Black'
}

export const factoryFinish: Finish = {
  paint: 'Crystal White Pearl',
  rails: false,
  wheelDesign: 'Covers',
  lamps: false,
  tint: 49,
  wheels: 'Silver',
}
