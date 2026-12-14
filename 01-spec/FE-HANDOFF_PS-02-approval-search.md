# FE Handoff — PS-02 โหมดค้นหา "สถานะการอนุมัติ / วันที่ยื่น" (web-shrine)

> เอกสารส่งต่อ Frontend · อัปเดต 2026-12-14 · เจ้าของ: ทีม SA
> เอกสารนี้เป็นสเปกพฤติกรรม/ข้อความของหน้าจอฉบับเดียว (ไม่มี Program Spec .docx แยก) ·
> `API-SPEC.md` §3.4.1 + `openapi.yaml` `GET /approvals` (สัญญา API) · UI/โค้ดอิง `SourceCode_MOI4/web-shrine` (branch `develop`)
> Backend พร้อมแล้วใน `api-shrine-app`/`api-shrine-internal` (commit `42f7b2f` / `7cecefc` บน `feature/moi4`)

---

## 1. สรุปงาน

เพิ่มตัวเลือก **"ค้นหาโดย" 2 โหมด** ในหน้าค้นหาคำขอ — โหมดเดิม (เลขที่คำขอ/ปี/จังหวัด/อำเภอ) **ไม่แตะ** · โหมดใหม่ค้นด้วย
ประเภทคำขอ + สถานะการอนุมัติ + ช่วงวันที่ยื่น เรียก `GET /approvals` แสดงตาราง และแถวที่ไม่ใช่คำขอที่ผู้ใช้บันทึกเอง → ปุ่ม "ดูรายละเอียด" สีเทา กดไม่ได้

ตัวอย่างหน้าตาจากระบบครอบครัว: ตัวเลือกโหมดเป็นการ์ด radio 2 ใบบนสุด → แถวเงื่อนไข 4 ช่อง + ปุ่ม "ล้างเงื่อนไข"/"ตรวจสอบ" → หัว "ผลการค้นหา พบ N รายการ" → ตาราง → แถบข้อความแจ้งใต้ตาราง
(ศาลเจ้า**ไม่มี**ชิปจำนวนแยกสถานะ เพราะไม่เรียก `/approvals/count`)

### 1.1 ตำแหน่งใน web-shrine (ต้องยืนยันกับ SA ก่อนเริ่ม — ข้อ 9.1)

โค้ดปัจจุบันของหน้าคำขอคือ `app/components/request/RequestScreen.vue` ที่ใช้ร่วม 5 เมนูผ่าน `app/pages/request/[menu].vue`
(`request` / `check` / `edit` / `approve` / `cancel`) — **เมนู "ติดตามผลการพิจารณา (104)" ใน Program-Spec ไม่มีใน web-shrine** (เมนู `approve` เป็นคิวเก่า "รายการที่รอบันทึกผลพิจารณา")

เมนู `check` / `edit` / `cancel` ใช้กรอบ "ค้นหารายการ…" (`needsLookup = true`) ซึ่งตรงกับโหมดเดิมของตัวอย่างครอบครัว ("ตรวจสอบ / แก้ไขรายการคำร้อง") →
**แนะนำให้ติดตั้งโหมดใหม่ใน 3 เมนูนี้** (`needsLookup`) ผ่านคอมโพเนนต์เดียวกัน ส่วนเมนู `request` และ `approve` ไม่เปลี่ยน

---

## 2. สัญญา API (`GET /approvals` = 3.4.1)

Base: `SHRINE_API_BASE` = `/api/civil-relational/shrine/v1` (`app/api/api-path.ts`, ยังมี `TODO(api-verify)` เรื่อง ingress) → **`GET {SHRINE_API_BASE}/approvals`** · cookie `token` (axios `withCredentials` ตั้งไว้แล้ว)

### 2.1 Query (ทั้งหมด optional)

| param | ชนิด | หน้าจอส่งเมื่อ | หมายเหตุ |
|---|---|---|---|
| `requestType` | number 1–6 | เลือกประเภท ≠ "ทั้งหมด" | ใช้ `REQUEST_TYPE_OPTIONS` ใน `request-form-composable.ts` (ตัดรายการ value 0 ออก) |
| `status` | `pending` \| `approved` \| `rejected` | เลือกสถานะ ≠ "ทั้งหมด" | ไม่ส่ง = ทั้ง 3 สถานะ (REC_STATUS 2/3/9) · **ชื่อ `status` ไม่ใช่ `officerApprove` ของระบบครอบครัว** |
| `requestDateFrom` / `requestDateTo` | number `YYYYMMDD` พ.ศ. | ผ่าน validate แล้ว | แปลงด้วย `fromPickerDate()` · ต้องส่งคู่กัน (กติกาหน้าจอ) |
| `page` | number ≥ 1 | ทุกครั้ง | |
| `pageSize` | number ≤ **100** | ทุกครั้ง | |
| `sortBy` / `sortOrder` / `keyword` | — | **ไม่ใช้** | ค่าเริ่มต้น: เรียงวันที่ยื่นล่าสุดก่อน |
| `requestRcode` | — | **ห้ามส่ง** | server ใช้สำนักทะเบียนจาก token (ค่าที่ส่งถูกเพิกเฉย) |
| `employeePid` / `officerPid` | — | **ห้ามส่งจากหน้านี้** | server บังคับ/เติมเอง (ผู้ไม่มีสิทธิ์นายทะเบียนถูกบังคับเป็นของตัวเอง) |

ตัวอย่าง: `GET /approvals?requestType=1&status=pending&requestDateFrom=25691201&requestDateTo=25691214&page=1&pageSize=100`

### 2.2 Response `200`

```json
{
  "data": [
    {
      "requestRcode": "7704", "requestId": 1200001, "requestDate": 25691210,
      "requestType": 1, "requestTypeDescription": "ขอตั้งศาลเจ้า",
      "requestorName": "สมชาย ใจดี", "shrineId": 0, "shrineName": "ศาลเจ้าแม่ทับทิม",
      "recordStatus": 2, "dateStatus": 25691211,
      "employeeName": "นางสาวกานดา รับคำ",
      "officerName": "", "officerPosition": "", "rejectReason": "",
      "isOwner": true
    }
  ],
  "pagination": { "page": 1, "pageSize": 100, "totalItems": 6, "totalPages": 1 }
}
```

- `recordStatus`: `2` รออนุมัติ · `3` อนุมัติ · `9` ไม่อนุมัติ (สถานะ 1 ยังไม่ส่งพิจารณา **ไม่ถูกส่งมา**)
- `isOwner`: `true` = ผู้ใช้ที่ล็อกอินเป็นผู้บันทึกคำขอเอง → ปุ่ม "ดูรายละเอียด" กดได้ · `false` → สีเทา กดไม่ได้ · **ไม่มีเลขบัตร (PID) ในผลลัพธ์ อย่าพยายามเทียบ PID เอง**
- ผู้ที่ไม่มีสิทธิ์นายทะเบียน (EMP_DB หลักที่ 33) จะเห็นเฉพาะคำขอของตัวเอง → ทุกแถว `isOwner = true` (FE ไม่ต้องรู้เรื่องสิทธิ์ — แค่ใช้ `isOwner`)
- **ไม่พบข้อมูล = `200` พร้อม `data: []`** (ไม่ใช่ 404 แบบตัวอย่างครอบครัว) — แต่ `run(..., { notFoundValue })` รองรับ 404 ไว้อยู่แล้ว ใส่ไว้กันพลาดได้

### 2.3 Error

| HTTP | ความหมาย | จัดการ |
|---|---|---|
| 400 | พารามิเตอร์ผิดรูปแบบ (เช่น `requestDateFrom > requestDateTo`) | ปกติไม่เกิดถ้า validate หน้าจอแล้ว → แสดงข้อความกลาง "ไม่สามารถค้นหาข้อมูลได้ กรุณาลองใหม่อีกครั้ง" |
| 401 / 403 / 504 | interceptor ใน `app/api/axios.ts` แสดง MessageBox + redirect ให้แล้ว | ไม่ต้องทำซ้ำ (403 = ไม่มีรหัสสำนักทะเบียนใน token) |
| 500 / อื่น ๆ | | ข้อความกลางข้างบน · **คงเงื่อนไขที่กรอกไว้** |

---

## 3. สิ่งที่ต้องทำ (ไฟล์ใน `SourceCode_MOI4/web-shrine/app`)

| งาน | ไฟล์ | ทำอะไร |
|---|---|---|
| Type | `types/request.d.ts` (เพิ่ม) | `ApprovalStatus`, `ApprovalListQuery`, `ApprovalListItem`, `ApprovalListResponse`, `ApprovalSearchRow` (ดูข้อ 4) |
| API service | `api/approval.ts` (**ใหม่**) | `class ApprovalService { searchApprovals(query) }` ใช้ `api` จาก `./axios` + `SHRINE_API_BASE` ตามแบบ `api/shrine.ts` |
| Store | `stores/request-approval-store.ts` (**ใหม่**) | setup store ใช้ `useRequestStateComposable().run`, ดึงทุกหน้าแล้วเก็บ `rows`, `summary` (ดูข้อ 5) |
| Composable | `composables/request-approval-composable.ts` (**ใหม่**) | ตัวเลือก dropdown, `validateRange()`, `toQuery()`, `toRow()`, helper แปลงวันที่ (ดูข้อ 4–6) |
| Component | `components/request/RequestApprovalSearch.vue` (**ใหม่**) | UI ทั้งหมดของโหมดใหม่ (ข้อ 6) |
| ผสานหน้า | `components/request/RequestScreen.vue` (แก้) | ใน `<section v-if="needsLookup">` ใส่ตัวเลือก "ค้นหาโดย" + `v-if` สลับโหมด (ข้อ 7) |
| Test | `tests/stores/`, `tests/composables/`, `tests/components/request/` | ข้อ 10 |

**ใช้คอมโพเนนต์/ยูทิลที่มีอยู่แล้ว ห้ามสร้างซ้ำ:** `HeaderTitle`, `Select`, `DatePicker`, `CustomButton`, `DataTable` (+`DataTablePagination` ในตัว), `alert-info`, `useNotifyComposable` (`showWarning`/`showApiError`), `useThaiDateComposable` (`todayBE`, `todayIso`, `toPickerDate`, `fromPickerDate`, `formatInputDate`), `useApiResponseComposable` (`toList`), `useRequestStateComposable` (`run`)

---

## 4. Type และ mapping

```ts
// types/request.d.ts
export type ApprovalStatus = "pending" | "approved" | "rejected";

export type ApprovalListQuery = {
  requestType?: number
  status?: ApprovalStatus
  requestDateFrom?: number
  requestDateTo?: number
  page?: number
  pageSize?: number
};

export type ApprovalListItem = {
  requestRcode: string
  requestId: number
  requestDate: number | null
  requestType: number | null
  requestTypeDescription: string
  requestorName: string
  shrineId: number | null
  shrineName: string
  recordStatus: number | null
  dateStatus: number | null
  employeeName: string
  officerName: string
  officerPosition: string
  rejectReason: string
  isOwner: boolean
};

export type ApprovalListResponse = {
  data: ApprovalListItem[]
  pagination: { page: number, pageSize: number, totalItems: number, totalPages: number }
};

/** แถวของ DataTable (ต้องมี pid) */
export type ApprovalSearchRow = ApprovalListItem & {
  pid: string // `${requestRcode}-${requestId}`
  requestNoLabel: string // "1200001 / 2569"
  requestDateLabel: string // "10/12/2569"
  statusLabel: string // รออนุมัติ | อนุมัติ | ไม่อนุมัติ
};
```

| คอลัมน์ (headers) | key | มาจาก | format |
|---|---|---|---|
| เลขที่คำขอ | `requestNoLabel` | `requestId`, `requestDate` | `${requestId} / ${String(requestDate).slice(0, 4)}` (ปี พ.ศ.) |
| ประเภทคำขอ | `requestTypeDescription` | `requestTypeDescription` | ตรง ๆ |
| วันที่ยื่นคำขอ | `requestDateLabel` | `requestDate` | `toPickerDate(requestDate)` → `dd/mm/yyyy` |
| ผู้ยื่นคำขอ | `requestorName` | `requestorName` | ตรง ๆ |
| ผู้ปฏิบัติงาน | `employeeName` | `employeeName` | ตรง ๆ |
| สถานะการอนุมัติ | `statusLabel` | `recordStatus` | slot `item.statusLabel` เป็น `v-chip`: 2 → "รออนุมัติ" (warning) · 3 → "อนุมัติ" (success) · 9 → "ไม่อนุมัติ" (error) |
| การดำเนินการ | `action` | `isOwner` | slot `item.action` ปุ่ม "ดูรายละเอียด" · `:disabled="!item.isOwner"` (สีเทา) |

`pid` ของ DataTable = `` `${requestRcode}-${requestId}` `` (ห้ามใช้ `requestId` อย่างเดียว เพราะซ้ำข้ามสำนักทะเบียนได้ในหลักการ)
`DataTable` ส่ง slot `item.<key>` ตามปกติของ `v-data-table` และส่ง `index` ต่อเนื่องให้ (ใช้คอลัมน์ "ลำดับ" ได้ถ้าต้องการ — ตัวอย่างครอบครัวไม่มี)

---

## 5. Service + Store (แนวทาง)

```ts
// api/approval.ts
import type { AxiosResponse } from "axios";
import api from "./axios";
import { SHRINE_API_BASE } from "./api-path";
import type { ApprovalListQuery, ApprovalListResponse } from "~/types/request";

/** ระบบพิจารณาคำร้อง (api-shrine โมดูล 3.4) */
export class ApprovalService {
  /** รายการคำขอสำหรับพิจารณา (3.4.1) pageSize สูงสุด 100 */
  async searchApprovals(query: ApprovalListQuery): Promise<ApprovalListResponse> {
    const { data }: AxiosResponse<ApprovalListResponse> = await api.get<ApprovalListResponse>(
      `${SHRINE_API_BASE}/approvals`,
      { params: query },
    );
    return data;
  }
}
```

**เรื่องแบ่งหน้า (สำคัญ):** `DataTable.vue` ส่ง `items` เข้า `v-data-table` แล้ว Vuetify ตัดหน้าเองฝั่ง client (prop `total-items` ไม่ใช่ server mode) →
ถ้าส่งเฉพาะหน้าที่ 2 ของ server ตารางจะว่าง — ให้ทำเหมือน `requestAllShrines` ใน `stores/verification-store.ts`: **วนดึงทุกหน้า (`pageSize = 100`) จน `page > totalPages`**
แล้วเก็บรวมใน `rows` ให้ `DataTable` แบ่งหน้าเอง (`:items="rows" :total-items="rows.length"`) · ค่าเริ่มต้นวันที่ = วันนี้ จึงปริมาณน้อย

```ts
// stores/request-approval-store.ts (โครง)
export const useRequestApprovalStore = defineStore("request-approval", () => {
  const { isLoading, error, run }: RequestStateComposable = useRequestStateComposable();
  const service: ApprovalService = new ApprovalService();
  const { toObject }: ApiResponseComposable = useApiResponseComposable();

  const rows: Ref<ApprovalSearchRow[]> = ref<ApprovalSearchRow[]>([]);
  const searched: Ref<boolean> = ref<boolean>(false); // true หลังกด "ตรวจสอบ" สำเร็จอย่างน้อย 1 ครั้ง
  const totalItems: ComputedRef<number> = computed<number>((): number => rows.value.length);

  async function search(query: ApprovalListQuery): Promise<boolean> { /* วนทุกหน้า → run() → map toRow → rows */ }
  function reset(): void { rows.value = []; searched.value = false; error.value = null; }

  return { isLoading, error, rows, searched, totalItems, search, reset };
});
```

- เรียก `run(..., { notFoundValue: [] })` เพื่อให้ 404 (ถ้ามี) = ไม่พบข้อมูล · ผล `ok: false` → page อ่าน `error.value` แล้ว `showApiError`/แสดงข้อความกลาง (pattern เดียวกับ store อื่น: **store ไม่ throw**)
- ผ่าน `toObject<ApprovalListResponse>(body, "data")` + `trimStrings` ที่ composable ทำให้ (backend บางช่องเป็น CHAR มีช่องว่างท้าย)
- ห้ามเก็บหรือคำนวณ PID ใน store

---

## 6. คอมโพเนนต์ `RequestApprovalSearch.vue`

### 6.1 Layout (อิงตัวอย่างครอบครัว + โครง `RequestScreen.vue`)

```
┌ ค้นหาโดย ───────────────────────────────────────────────────────────┐   ← อยู่ใน RequestScreen (ข้อ 7)
│ (•) เลขที่คำขอ / ปี  (เดิม)     ( ) สถานะการอนุมัติ / วันที่ยื่น [ใหม่] │
├────────────────────────────────────────────────────────────────────┤
│ [ประเภทคำขอ ▾] [สถานะการอนุมัติ ▾] [วันที่ยื่น ตั้งแต่ 📅] [ถึงวันที่ 📅] [ล้างเงื่อนไข] [ตรวจสอบ] │
└────────────────────────────────────────────────────────────────────┘
ผลการค้นหา  พบ 6 รายการ
┌ ตาราง 7 คอลัมน์ (DataTable) ───────────────────────────────────────┐
└────────────────────────────────────────────────────────────────────┘
ⓘ ดำเนินการได้เฉพาะคำขอที่ผู้ปฏิบัติงานที่เข้าสู่ระบบเป็นผู้บันทึกเอง …   ← alert-info
```

ใช้ `v-row`/`v-col` แบบเดียวกับ section ค้นหาเดิม (`cols="12" md="3"` สำหรับ 4 ช่อง, ปุ่ม `cols="auto"`) · หัวข้อ `h2.text-h6.text-primary.font-weight-bold` ตามของเดิม · ปุ่มค้นหาใช้ `CustomButton text="ตรวจสอบ" icon="mdi-magnify"`, ล้างใช้ `variant="outlined"` · สถานะหน้า: `isLoading` → `:loading` ที่ปุ่ม + ปิดปุ่มซ้ำ

### 6.2 ช่องกรอก

| ช่อง | component | ตัวเลือก / ค่าเริ่มต้น |
|---|---|---|
| ประเภทคำขอ | `Select` | `ทั้งหมด` (value `null`) + `REQUEST_TYPE_OPTIONS` ที่ value ≠ 0 · เริ่มที่ `ทั้งหมด` |
| สถานะการอนุมัติ | `Select` | `ทั้งหมด` (null), `รออนุมัติ`=`pending`, `อนุมัติ`=`approved`, `ไม่อนุมัติ`=`rejected` · เริ่มที่ `ทั้งหมด` |
| วันที่ยื่นคำขอ ตั้งแต่ | `DatePicker` (`v-model` = `"dd/mm/yyyy"` พ.ศ.) | เริ่ม = วันนี้ (`toPickerDate(todayBE())`) · `:max="todayIso()"` |
| ถึงวันที่ | `DatePicker` | เริ่ม = วันนี้ · `:max="todayIso()"` · `:min` = วัน "ตั้งแต่" (แปลงเป็น ISO ค.ศ.) |

⚠️ `DatePicker` รับ `min`/`max` เป็น ISO ค.ศ. (`YYYY-MM-DD`) แต่ `v-model` เป็น `dd/mm/yyyy` **พ.ศ.** — ต้องเขียน helper แปลง `dd/mm/yyyy`(พ.ศ.) → `yyyy-mm-dd`(ค.ศ.) (ลบ 543) สำหรับ `:min` ของช่อง "ถึงวันที่"
ช่องวันที่มี `clearable` เป็นค่าเริ่มต้น → เมื่อผู้ใช้ล้าง จะได้ค่าว่าง ต้องจัดการตามข้อ 6.3

### 6.3 กติกา validate (ก่อนเรียก API · ข้อความไทยตามนี้ · ใช้ `showWarning`)

| ลำดับ | เงื่อนไข | ข้อความ | เรียก API? |
|---|---|---|---|
| 1 | วันที่ช่องเดียวว่าง อีกช่องมีค่า | `กรุณาระบุวันที่ให้ครบทั้งสองช่อง` | ไม่ |
| 2 | `to < from` (เทียบ `fromPickerDate()` เป็นตัวเลข) | `ช่วงวันที่ไม่ถูกต้อง` | ไม่ |
| 3 | วันที่ > วันนี้ (พิมพ์/ค่าค้าง) | `วันที่ต้องไม่เกินวันปัจจุบัน` | ไม่ |

- ทั้งสองช่องว่าง = ส่งโดยไม่มี `requestDateFrom/To` ได้ (ค้นทั้งหมดของสำนักทะเบียนที่ตนมีสิทธิ์)
- ผลลัพธ์ API: `rows.length === 0` → แสดงข้อความ **"ไม่พบข้อมูล"** แทนตาราง (ไม่แสดง DataTable) · error → `ไม่สามารถค้นหาข้อมูลได้ กรุณาลองใหม่อีกครั้ง` และ**คงเงื่อนไขเดิม** (ไม่ reset ฟอร์ม)

### 6.4 ปุ่มและพฤติกรรม

- **ตรวจสอบ**: validate → `store.search(toQuery())` → ตั้ง `searched = true` → แสดงหัว "ผลการค้นหา พบ {rows.length} รายการ" (นับจาก `rows` ที่ดึงครบแล้ว) + ตาราง
- **ล้างเงื่อนไข**: คืน 4 ช่องเป็นค่าเริ่มต้น + `store.reset()` (ล้างตาราง/หัวผล)
- **ดูรายละเอียด** (เฉพาะ `isOwner`): ดูข้อ 8 · แถวที่ `isOwner=false` → ปุ่ม `disabled` สีเทา **และห้ามให้ double-click แถวเปิดได้ด้วย** (ถ้าใช้ `row-clickable`/`@dblclick:row` ต้องเช็ค `isOwner` ก่อน — แนะนำไม่เปิด `row-clickable` เลย ให้ปุ่มเป็นทางเดียว)
- แถบข้อความใต้ตาราง (`alert-info`): `ดำเนินการได้เฉพาะคำขอที่ผู้ปฏิบัติงานที่เข้าสู่ระบบเป็นผู้บันทึกเอง คำขอของผู้ปฏิบัติงานคนอื่นแสดงในรายการได้ แต่กดดำเนินการไม่ได้` — แสดงเมื่อมีตาราง (หรือแสดงเฉพาะเมื่อมีแถวที่ `isOwner=false` ก็ได้ — ปรึกษา UX)
- ป้ายสถานะใช้ `v-chip size="small"` ไม่แสดงรายละเอียดอื่น (ไม่ต้องโชว์ `rejectReason`/`officerName` ในตาราง)

---

## 7. ผสานเข้า `RequestScreen.vue`

ใน `<section v-if="needsLookup" class="mt-4">` ปัจจุบันมีหัวข้อ + แถวค้นหาเดิม ให้:

1. เพิ่ม `searchBy: Ref<"requestNo" | "approval">` (ค่าเริ่มต้น `"requestNo"`) และ `<v-radio-group v-model="searchBy" inline>` 2 ตัวเลือก ("เลขที่คำขอ / ปี" · "สถานะการอนุมัติ / วันที่ยื่น" + `v-chip size="x-small" color="primary"` "ใหม่") วางไว้**บนสุด**ของ section
2. ห่อแถวเดิมด้วย `v-if="searchBy === 'requestNo'"` — **ไม่แก้ตรรกะเดิม** (`onSearch`, `lookupNo/Year/Province/Office`, `hasResult`)
3. เพิ่ม `<RequestApprovalSearch v-else @open="openApprovalRequest" />`
4. `watch(searchBy)` → **ล้างค่าของโหมดก่อนหน้า** (โหมดเดิม: `lookupNo/Year/Province/Office = ""/null`, `hasResult = false`; โหมดใหม่: `store.reset()` + คืนค่าเริ่มต้นของ 4 ช่อง) — กติกา "สลับโหมดล้างค่าและผลการค้นหา"
5. สองโหมดไม่ใช้เงื่อนไขร่วมกัน และ **ไม่เรียก API ของอีกโหมด**
6. เมนู `request` (ไม่ใช่ `needsLookup`) และ `approve` ไม่เปลี่ยน · section "ผลลัพธ์" (`hasResult`) ด้านล่างใช้ร่วมต่อได้เหมือนเดิม — เมื่อ `openApprovalRequest` เรียกให้ตั้ง `hasResult = true`

---

## 8. "ดูรายละเอียด" — เปิดคำขอ

โค้ดปัจจุบัน (`onSearch`/`showApprove`) เปิดฟอร์มโดยตั้ง `form.requestNo` + `form.requestYear` แล้ว `hasResult = true` (ยังเป็น stub — **ฟอร์มยังไม่ผูก API 2.1.2**) ดังนั้นตอนนี้ให้ทำแบบเดียวกัน:

```ts
function openApprovalRequest(row: ApprovalSearchRow): void {
  if (!row.isOwner) return; // กันซ้ำอีกชั้น
  form.value.requestNo = String(row.requestId);
  form.value.requestYear = String(row.requestDate ?? "").slice(0, 4); // พ.ศ.
  selectedRequest.value = { requestRcode: row.requestRcode, requestId: row.requestId }; // เก็บ key ไว้ให้งานผูก 2.1.2
  hasResult.value = true;
}
```

เมื่อทีมผูกฟอร์มกับ API จริง ให้โหลดด้วย **`2.1.2 GET /requests/{requestRcode}/{requestId}`** (ใช้ `selectedRequest`) — คำขอที่ `recordStatus` = 2/3/9 หรือถูกจำหน่าย แสดง**อ่านอย่างเดียว** (ตาม PS-03 ข้อ 8)
แถวที่ได้จากโหมดนี้เป็น 2/3/9 เสมอ จึงควรเข้าฟอร์มแบบอ่านอย่างเดียวทุกกรณี (ปุ่มบันทึก/ปรับปรุงซ่อน) — ยืนยันกับ SA ว่าเมนู `edit`/`cancel` จะรองรับคำขอสถานะ 2/3/9 อย่างไร (ข้อ 9.3)

---

## 9. ประเด็นที่ต้องยืนยันก่อน/ระหว่างทำ

| # | ประเด็น | ค่าที่ใช้ไปก่อน |
|---|---|---|
| 9.1 | โหมดใหม่อยู่ในเมนูไหนของ web-shrine | ใส่ใน `check`/`edit`/`cancel` (`needsLookup`) ผ่านคอมโพเนนต์เดียว · เมนู `approve` ไม่เปลี่ยน |
| 9.2 | ตัวเลขใน header "พบ N รายการ" | นับจากรายการที่ดึงครบแล้ว (ไม่มีชิปแยกสถานะ) |
| 9.3 | คำขอสถานะ 1 (ยังไม่ส่งพิจารณา = ยังแก้ไขได้) **ไม่อยู่ในผลของโหมดนี้** — เมนู `edit`/`cancel` ที่ต้องแก้คำขอร่าง ยังต้องใช้โหมดเดิม | เปิดอ่านอย่างเดียวเท่านั้น จากโหมดนี้ |
| 9.4 | `isOwner` เป็นการควบคุมที่หน้าจอ — `2.1.2` ยังไม่ตรวจเจ้าของที่ server | ถ้าต้องบังคับจริง ต้องให้ SA เพิ่มตรวจที่ backend |
| 9.5 | `SHRINE_API_BASE` ยังมี `TODO(api-verify)` | ตรวจ path ingress จริงของ `/approvals` ก่อนทดสอบกับ dev |
| 9.6 | ภาพ Figma เฟรม PS-02 ยังไม่ปรับ | ทีม UX ปรับตามเอกสารนี้ (ห้ามเพิ่ม/ลดเฟรม ห้ามเปลี่ยนรหัส PS-02) |

---

## 10. Test checklist (vitest — ใช้แพตเทิร์น `tests/stores/award-store.test.ts`, `tests/components/request/RequestScreen.test.ts`)

**composable / validate**
- [ ] วันที่ช่องเดียว → `กรุณาระบุวันที่ให้ครบทั้งสองช่อง` และไม่เรียก service
- [ ] `to < from` → `ช่วงวันที่ไม่ถูกต้อง` · วันที่อนาคต → `วันที่ต้องไม่เกินวันปัจจุบัน`
- [ ] `toQuery()`: "ทั้งหมด" ไม่ส่ง `requestType`/`status` · วันที่แปลง `dd/mm/yyyy` พ.ศ. → `YYYYMMDD` ถูก · ไม่ส่ง `requestRcode`/`employeePid`/`officerPid`
- [ ] `toRow()`: `pid`, `requestNoLabel` (`1200001 / 2569`), `requestDateLabel`, `statusLabel` ครบ 3 สถานะ, ค่า `null` ของ `requestDate` ไม่พัง

**store**
- [ ] วนดึงทุกหน้า (`totalPages = 3` → เรียก 3 ครั้ง, `pageSize = 100`) แล้วรวมแถว
- [ ] `data: []` → `rows = []` (ไม่ error) · 404 → ไม่ error (notFoundValue)
- [ ] 500 → `ok: false`, `rows` เดิมไม่หาย/เงื่อนไขไม่ถูกล้าง · `reset()` ล้างครบ

**component / screen**
- [ ] เปิดมาโหมดเดิม ช่องโหมดใหม่ไม่แสดง · สลับโหมดแล้วค่า/ผลของโหมดก่อนหน้าถูกล้าง
- [ ] ค่าเริ่มต้นช่องวันที่ = วันนี้ · "ล้างเงื่อนไข" คืนค่าเริ่มต้นและล้างตาราง
- [ ] `isOwner=false` → ปุ่มดูรายละเอียด disabled และ `openApprovalRequest` ไม่ทำงานแม้เรียกตรง
- [ ] `data` ว่าง → แสดง "ไม่พบข้อมูล" ไม่แสดงตาราง · error → ข้อความกลาง + เงื่อนไขคงเดิม
- [ ] โหมดเดิมยังทำงานตามเดิม (เทสต์เดิมใน `RequestScreen.test.ts` ต้องผ่านโดยไม่แก้)

คำสั่ง: `bun run test` · `bun run lint` · `bun run typecheck` (จาก `SourceCode_MOI4/web-shrine`)

---

## 11. ข้อมูลจำลองระหว่างรอ backend ขึ้น dev

ใช้ `app/composables/mock-composable.ts` (ดูวิธีใช้ในหน้าที่มีอยู่) หรือ mock service ในเทสต์ด้วยตัวอย่างข้อ 2.2 — ควรมีอย่างน้อย: แถว `isOwner:true` และ `false` ปนกัน, ครบทั้ง 3 สถานะ,
ประเภทคำขอ 1 และ 4 (ชื่อยาว), `requestorName` ยาว (ทดสอบตัดบรรทัด), และ `data: []`

## 12. อ้างอิง

| เอกสาร | ใช้เพื่อ |
|---|---|
| `API-SPEC.md` §3.4.1, §6 · `openapi.yaml` `/approvals` | สัญญา API |
| `Program Specification – ตรวจสอบ แก้ไขรายการคำร้อง (เพิ่มเงื่อนไขการค้นหา).docx` (ตัวอย่างครอบครัว) | ภาพหน้าตา/layout อ้างอิง (มีภาพหน้าจอ) |
| `web-shrine/CONVENTION.md`, `app/api/shrine.ts`, `app/stores/award-store.ts`, `app/stores/verification-store.ts` | แพตเทิร์นโค้ดที่ต้องเดินตาม |
