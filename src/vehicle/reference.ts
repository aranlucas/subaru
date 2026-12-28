// Calibrated on the visible wheel faces, grille and hatch emblems, plate
// recesses, and support lines of the unsquashed photo silhouette. The
// targets are deliberately off-centre on the two three-quarter views.
export const gallery='https://www.cars.com/research/subaru-forester-2020/'
export const references=[
  {
    "id": "front-angle",
    "label": "Front three-quarter",
    "eye": [
      -9.334842,
      1.486664,
      5.551565
    ],
    "target": [
      -0.124662,
      0.688844,
      -0.199638
    ],
    "fov": 13.463481,
    "width": 1024,
    "height": 676,
    "source": "https://platform.cstatic-images.com/xxlarge/in/v2/stock_photos/8ffb91e2-c376-4a5a-bc34-660a9d13d4f2/628b899e-2f13-4594-b76a-d4af18552976.png"
  },
  {
    "id": "side",
    "label": "Driver side",
    "eye": [
      0.004237,
      1.492597,
      10.253281
    ],
    "target": [
      0.018827,
      0.794904,
      0.000027
    ],
    "fov": 18.640933,
    "width": 1024,
    "height": 676,
    "source": "https://platform.cstatic-images.com/xxlarge/in/v2/stock_photos/8ffb91e2-c376-4a5a-bc34-660a9d13d4f2/273b7646-76a9-4393-927f-2b7705f1d955.png"
  },
  {
    "id": "rear-angle",
    "label": "Rear three-quarter",
    "eye": [
      8.037036,
      0.976981,
      -5.120976
    ],
    "target": [
      0.169742,
      0.772321,
      0.248695
    ],
    "fov": 15.846963,
    "width": 1024,
    "height": 676,
    "source": "https://platform.cstatic-images.com/xxlarge/in/v2/stock_photos/8ffb91e2-c376-4a5a-bc34-660a9d13d4f2/04e186c9-6fae-40aa-8b81-757a89d5894e.png"
  },
  {
    "id": "front",
    "label": "Front",
    "eye": [
      -8.409836,
      1.258933,
      0.002443
    ],
    "target": [
      0,
      0.777628,
      -0.000794
    ],
    "fov": 17.077176,
    "width": 1024,
    "height": 676,
    "source": "https://platform.cstatic-images.com/xxlarge/in/v2/stock_photos/8ffb91e2-c376-4a5a-bc34-660a9d13d4f2/3af78307-c116-4b59-a405-42160f3c559a.png"
  },
  {
    "id": "rear",
    "label": "Rear",
    "eye": [
      17.226307,
      0.674431,
      -0.054479
    ],
    "target": [
      0.00002,
      0.827991,
      0.005652
    ],
    "fov": 7.336085,
    "width": 1024,
    "height": 676,
    "source": "https://platform.cstatic-images.com/xxlarge/in/v2/stock_photos/8ffb91e2-c376-4a5a-bc34-660a9d13d4f2/3b7dda20-ea43-4380-95c0-c98c1c4e28f5.png"
  }
] as const
export type Reference=typeof references[number]
export const referenceById=(id?:string)=>references.find(item=>item.id===id)
