import { z } from 'zod'
import { actions, conditions, partIds, type Condition } from '../src/data/catalog'
import { type Paint, finishes } from '../src/data/finish'
import { validDay } from '../src/data/maintenance'
import { isPushEndpoint } from '../src/data/reminders'

const day = z.string().date().refine(validDay)
const past = day.refine((value) => value <= new Date(Date.now() + 86400000).toISOString().slice(0, 10))
const miles = z.number().int().min(0).max(9999999).nullable()
const dashboard = z.strictObject({
  asOf: past,
  valueDate: past.optional(),
  recallDate: past.optional(),
  tradeIn: z.number().int().min(0).max(999999).optional(),
  recalls: z.number().int().min(0).max(999).optional(),
  registration: z.union([day, z.literal('')]).optional(),
  tireName: z.string().max(130),
  tireSize: z.string().max(68),
  treadYears: z.number().int().min(0).max(100).optional(),
  brakeMonths: z.number().int().min(0).max(120).optional(),
  tread: z.array(z.number().min(0).max(32).nullable()).length(4).optional(),
})
const settings = z.strictObject({
  mileage: miles,
  mileageDate: past.optional(),
  startDate: z.union([past, z.literal('')]),
  use: z.array(z.enum(Object.keys(conditions) as Condition[])).max(10),
  rails: z.boolean().optional(),
  wheelDesign: z.enum(['Covers','Alloy']).optional(),
  paint: z.enum(Object.keys(finishes) as Paint[]),
  tint: z.number().min(0).max(100),
  lamps: z.boolean(),
  wheels: z.enum(['Silver', 'Graphite', 'Black']),
  dashboard: dashboard.optional(),
})
const entry = z
  .strictObject({
    id: z
      .string()
      .regex(
        /^(?:care-\d{4}-\d{2}-\d{2}|owner-\d{4}-\d{2}-\d{2}-rear-pads|[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12})$/i,
      ),
    date: past,
    mileage: miles,
    cost: z.number().min(0).max(9999999.99).nullable(),
    shop: z.string().max(256),
    notes: z.string().max(6500),
    kind: z.enum(['service', 'registration']).optional(),
    work: z
      .array(z.strictObject({ part: z.enum(partIds), action: z.enum(actions) }))
      .max(partIds.length),
    reportId: z.literal('car-care').optional(),
    page: z.number().int().positive().max(160).optional(),
  })
  .refine(
    (e) =>
      (!!e.notes.trim() || e.work.length > 0) &&
      new Set(e.work.map((w) => w.part)).size === e.work.length,
  )
export const mutation = z
  .strictObject({
    version: z.number().int().min(1),
    settings,
    entries: z.array(entry).max(1600),
  })
  .refine((x) => new Set(x.entries.map((e) => e.id)).size === x.entries.length)

export const reminderRequest = z.strictObject({
  endpoint: z.string().max(1024).refine(isPushEndpoint).optional(),
  keys: z
    .strictObject({
      p256dh: z.string().regex(/^[\w-]{87}=?$/),
      auth: z.string().regex(/^[\w-]{22}={0,2}$/),
    })
    .optional(),
})
