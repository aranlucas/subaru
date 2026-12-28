// Calibrated on the visible wheel faces, grille and hatch emblems, plate
// recesses, and support lines of the unsquashed photo silhouette. The
// targets are deliberately off-centre on the two three-quarter views.
export const gallery = 'https://www.cars.com/research/subaru-forester-2020/'
export const references = [
  {
    id: 'front-angle',
    label: 'Front three-quarter',
    eye: [-9.386766, 1.476787, 5.577097],
    target: [-0.123665, 0.690517, -0.198344],
    fov: 13.382162,
    width: 1024,
    height: 676,
    source:
      'https://platform.cstatic-images.com/xxlarge/in/v2/stock_photos/8ffb91e2-c376-4a5a-bc34-660a9d13d4f2/628b899e-2f13-4594-b76a-d4af18552976.png',
    roll: -0.0018292,
  },
  {
    id: 'side',
    label: 'Driver side',
    eye: [0.05031, 1.452036, 10.015046],
    target: [0.017984, 0.796759, -0.000058],
    fov: 19.1181,
    width: 1024,
    height: 676,
    source:
      'https://platform.cstatic-images.com/xxlarge/in/v2/stock_photos/8ffb91e2-c376-4a5a-bc34-660a9d13d4f2/273b7646-76a9-4393-927f-2b7705f1d955.png',
    roll: -0.0052478,
  },
  {
    id: 'rear-angle',
    label: 'Rear three-quarter',
    eye: [7.2565, 1.299667, -4.65434],
    target: [0.189735, 0.731203, 0.272164],
    fov: 17.552924,
    width: 1024,
    height: 676,
    source:
      'https://platform.cstatic-images.com/xxlarge/in/v2/stock_photos/8ffb91e2-c376-4a5a-bc34-660a9d13d4f2/04e186c9-6fae-40aa-8b81-757a89d5894e.png',
    roll: 0.0397346,
  },
  {
    id: 'front',
    label: 'Front',
    eye: [-8.490684, 1.264741, 0.002921],
    target: [0, 0.777472, -0.000793],
    fov: 16.888969,
    width: 1024,
    height: 676,
    source:
      'https://platform.cstatic-images.com/xxlarge/in/v2/stock_photos/8ffb91e2-c376-4a5a-bc34-660a9d13d4f2/3af78307-c116-4b59-a405-42160f3c559a.png',
    roll: -0.0006414,
  },
  {
    id: 'rear',
    label: 'Rear',
    eye: [17.035643, 0.716015, -0.054137],
    target: [0.000019, 0.822361, 0.005329],
    fov: 7.415307,
    width: 1024,
    height: 676,
    source:
      'https://platform.cstatic-images.com/xxlarge/in/v2/stock_photos/8ffb91e2-c376-4a5a-bc34-660a9d13d4f2/3b7dda20-ea43-4380-95c0-c98c1c4e28f5.png',
    roll: 0.0045498,
  },
] as const
export type Reference = (typeof references)[number]
export const referenceById = (id?: string) => references.find((item) => item.id === id)
