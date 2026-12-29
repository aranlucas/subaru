import cameras from './cameras.json'

// Calibrated on the visible wheel faces, grille and hatch emblems, plate
// recesses, and support lines of the unsquashed photo silhouette. The
// targets are deliberately off-centre on the two three-quarter views.
export const gallery = 'https://www.cars.com/research/subaru-forester-2020/'
export const references = [
  {
    id: 'front-angle',
    ...cameras['front-angle'],
    steering: 30.4,
    source:
      'https://platform.cstatic-images.com/xxlarge/in/v2/stock_photos/8ffb91e2-c376-4a5a-bc34-660a9d13d4f2/628b899e-2f13-4594-b76a-d4af18552976.png',
  },
  {
    id: 'side',
    ...cameras['side'],
    source:
      'https://platform.cstatic-images.com/xxlarge/in/v2/stock_photos/8ffb91e2-c376-4a5a-bc34-660a9d13d4f2/273b7646-76a9-4393-927f-2b7705f1d955.png',
  },
  {
    id: 'rear-angle',
    ...cameras['rear-angle'],
    source:
      'https://platform.cstatic-images.com/xxlarge/in/v2/stock_photos/8ffb91e2-c376-4a5a-bc34-660a9d13d4f2/04e186c9-6fae-40aa-8b81-757a89d5894e.png',
  },
  {
    id: 'front',
    ...cameras['front'],
    source:
      'https://platform.cstatic-images.com/xxlarge/in/v2/stock_photos/8ffb91e2-c376-4a5a-bc34-660a9d13d4f2/3af78307-c116-4b59-a405-42160f3c559a.png',
  },
  {
    id: 'rear',
    ...cameras['rear'],
    source:
      'https://platform.cstatic-images.com/xxlarge/in/v2/stock_photos/8ffb91e2-c376-4a5a-bc34-660a9d13d4f2/3b7dda20-ea43-4380-95c0-c98c1c4e28f5.png',
  },
] as const
export type Reference = (typeof references)[number]
export const referenceById = (id?: string) => references.find((item) => item.id === id)
