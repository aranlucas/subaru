import cameras from './cameras.json'
import poses from './studioPoses.json'

export const gallery = 'https://www.cars.com/research/subaru-forester-2020/'
const stock =
  'https://platform.cstatic-images.com/xxlarge/in/v2/stock_photos/8ffb91e2-c376-4a5a-bc34-660a9d13d4f2/'
export const groups = ['Exterior', 'Interior', 'Under the hood'] as const

// Each photograph has its own lens and pose. Share the physical landmarks
// across views so a close-up never changes the proportions of the parts.
function match<K extends keyof typeof cameras>(id: K, group: (typeof groups)[number], asset: string) {
  return { id, group, ...cameras[id], source: stock + asset + '.png' }
}

export const references = [
  { ...match('front-angle', 'Exterior', '628b899e-2f13-4594-b76a-d4af18552976'), steering: poses['front-angle'].steering },
  match('side', 'Exterior', '273b7646-76a9-4393-927f-2b7705f1d955'),
  match('rear-angle', 'Exterior', '04e186c9-6fae-40aa-8b81-757a89d5894e'),
  match('front', 'Exterior', '3af78307-c116-4b59-a405-42160f3c559a'),
  match('rear', 'Exterior', '3b7dda20-ea43-4380-95c0-c98c1c4e28f5'),
  match('front-passenger', 'Exterior', '959dc5b3-ac53-4dcd-8657-1e189f50c72f'),
  match('rear-driver', 'Exterior', '19874df8-25b4-4939-8c9e-b57457568c5c'),
  match('passenger', 'Exterior', '0ea4e473-e612-4e2f-9158-af3a83f13dba'),
  match('cargo', 'Interior', 'f3fbbe69-62e0-4dd2-a883-eb7daae53ab5'),
  match('dashboard', 'Interior', '69c4b010-3ee0-40f6-a46c-9bb0203d76f9'),
  match('driver', 'Interior', 'e1d9d7ac-be04-4e2c-b9f2-07c3ddfe3222'),
  match('center-stack', 'Interior', 'd3457e8d-9fb9-4a71-80f0-6ed8ada7b8ab'),
  match('front-seats', 'Interior', '67503dea-2d41-4b3e-9687-9faf06ed35a0'),
  match('passenger-dash', 'Interior', 'f6b9c43f-35ce-426e-a043-1386a681a348'),
  match('rear-seats', 'Interior', '123b2270-eb0c-4389-a79e-5ce300995fd5'),
  match('armrest', 'Interior', '0bfe59fd-636f-4444-9e6e-185dcf232496'),
  match('engine-bay', 'Under the hood', '079ded33-f383-408b-ba8b-af5e52547645'),
] as const
export type Reference = (typeof references)[number]
export const referenceById = (id?: string) => references.find((item) => item.id === id)
