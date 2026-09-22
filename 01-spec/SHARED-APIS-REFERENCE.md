# SHARED-APIS-REFERENCE — คู่มืออ้างอิง "1.1 ระบบร่วม" สำหรับ Frontend

> เอกสารเสริมของ `API-SPEC.md` กลุ่มที่ 1 (API ที่มีอยู่แล้ว) — รวบรวมตัวอย่างโค้ดจริงจาก
> `web-request-family` (ต้นแบบ Nuxt ที่ implement เสร็จจริง) ให้ dev ฝั่ง frontend ของโปรเจกต์ศาลเจ้า
> ศึกษา pattern การเรียก "ระบบร่วม" ได้เร็วขึ้น โดยไม่ต้องไปไล่โค้ดเอง
> อัปเดตล่าสุด: 2026-09-15 · แหล่งอ้างอิง: `web-request-family` (branch `develop` — ไม่มีบรานช์ `sit`
> ในรีโพนี้ ต่างจากที่เอกสารอื่นระบุไว้ ตรวจสอบกับทีมอีกครั้งว่าใช้บรานช์ไหนเป็นทางการ)

---

## 1. หลักการ: web เรียก "1.1 ระบบร่วม" ตรงเอง ไม่ผ่าน backend ของโปรเจกต์

`web` (Nuxt) กับ API ทั้งหมด (รวมระบบร่วม) อยู่หลัง gateway โดเมนเดียวกัน (production คือ
`e-service4.bora.dopa.go.th`) — `app/api/axios.ts` จึงตั้ง `baseURL: "/"` (relative เสมอ) แล้วสร้าง
service class/function แยกไฟล์ต่อระบบร่วมแต่ละตัวใน `app/api/<service>.ts` เรียก path เต็มตรง ๆ **ไม่ผ่าน
backend ของโปรเจกต์เอง** (`api-shrine-app`/`api-shrine-internal`) เลย

มีแค่ business API ของโปรเจกต์เอง (`2.x`/`3.x` ของศาลเจ้า) เท่านั้นที่ผ่าน `api-shrine-app`

รูปแบบไฟล์ต้นแบบ (คัดลอก pattern นี้เวลาสร้าง `app/api/<service>.ts` ของศาลเจ้า):

```ts
// ตัวอย่างจาก web-request-family/app/api/docctl.ts
import api from "./axios";

const prefix = "/api/civil-relational/docctl/v1";

export const getDocId = async (docPlace: number, docReg = 1, docType = 0, docTypeSub = 0): Promise<number> => {
  const res = await api.get(`${prefix}/next/${docPlace}/${docReg}/${docType}/${docTypeSub}`);
  return res.data?.documentId;
};
```

---

## 2. รายการ 1.1.x — ยืนยันแล้ว vs ต้องสอบถามเพิ่ม

| เส้น | ชื่อ | Method | Path จริงที่ยืนยันแล้ว | อ้างอิงโค้ด |
|---|---|:--:|---|---|
| `1.1.1` | SSO Login Info | GET | `/api/sso/login/v1/info` | `web-request-family/app/api/auth.ts` — `AuthService.getUserInfo()` |
| `1.1.7` (ขอเลข preview) | gendocctl — ขอเลขที่ preview | GET | `/api/civil-relational/docctl/v1/next/{docPlace}/{docReg}/{docType}/{docTypeSub}` | `web-request-family/app/api/docctl.ts` — `getDocId()` |
| `1.1.7` (ยืนยัน/persist) | gendocctl — persist เลขจริง | POST/PUT | `/api/civil-relational/docctl/v1/` (`POST /`, `PUT /{docPlace}/{docReg}/{docType}/{docTypeSub}`) | ฝั่ง backend เท่านั้น — `api-request-family-internal/src/repository/docctl-repository.ts`, ports มาที่ `api-shrine-internal/src/repository/docctl-repository.ts` แล้ว (ดู BE-12) |
| `1.1.2`/`1.1.3`/`1.1.6` (tabdb/tabdb-desc, prefix รวม) | Rcode / CATM / รหัสอาชีพ | GET | prefix กลาง **`/api/tabdb/tabdb/v1/...`** — ยืนยัน pattern จริงจาก `catm/list/cc/{cc}/aa`, `title/`, `nationality` (ไม่พบเส้น `rcode/` หรือ `occu/` ตรง ๆ ในไฟล์นี้ — ดูหมายเหตุด้านล่าง) | `web-request-family/app/api/tabdb.ts` — `TabdbService.getDistricts()/getTitles()/getNationalities()` |
| `1.1.4` | ค้นหาข้อมูลบุคคลจากเลขประจำตัวประชาชน (ORS) | GET | **`/api/civil/cer-population/v1/population/{personalId}`** — ยืนยันแล้วจากทีม SA (15/9/2026), แก้ไข `API-Spec_SHRINE_v1.xlsx`/`API-SPEC.md`/`openapi.yaml` ให้ตรงแล้ว (endpoint เดิมที่เอกสารระบุ `/api/ors/pop/v1/{pid}` ไม่ตรงกับที่เรียกจริง) | `web-request-family/app/api/population.ts` — `getPop()` |

### ❓ ต้องสอบถามเพิ่ม (ไม่พบการเรียกใช้จริงใน `web-request-family` หรือ `api-request-family-internal`)

- **`1.1.2` (ค้นหาสำนักทะเบียน, Rcode)** — `tabdb.ts` มีแค่ `getDistricts()`/`getTitles()`/`getNationalities()`
  ไม่มีเมธอดเรียก `.../rcode/` ตรง ๆ (มีแต่ field `rcode` ที่เป็นส่วนหนึ่งของ response อื่น) — น่าจะยังใช้ prefix
  `/api/tabdb/tabdb/v1/rcode/` เดียวกัน แต่ **ยังไม่มีโค้ดจริงยืนยัน 100%** ต้องถามทีมที่เคยเรียกเส้นนี้จริง
  หรือทดสอบยิงตรงกับ gateway ก่อนเขียนโค้ดจริง
- **`1.1.5` (ค้นหาบ้านจากเลขรหัสประจำบ้าน, ORS)** — **ไม่พบการเรียกใช้จริงที่ไหนเลย** ทั้งใน
  `web-request-family` และ `api-request-family-internal` (คำว่า "house" ที่เจอในโค้ดเป็นแค่ชื่อ
  tab/field ของฟอร์ม ไม่ใช่ API call) ต้องถามทีมที่เคยทำระบบร่วมนี้โดยตรงว่า path/response จริงเป็นอย่างไร
- **`1.1.6` (ค้นหารหัสอาชีพ)** — เช่นเดียวกับ `1.1.2` ไม่มีเมธอดเรียก `.../occu/` ตรง ๆ ใน `tabdb.ts`
  น่าจะ prefix เดียวกันแต่ยังไม่มีโค้ดจริงยืนยัน
- **`1.1.8` (ตรวจสอบบัตรประจำตัวประชาชน, Smart Card)** — **ไม่พบการเรียกใช้จริงที่ไหนเลย** ไม่มีไฟล์/ฟังก์ชัน
  ที่เกี่ยวกับ idcard, checkcard, smartcard, หรือ laser ในทั้ง 2 repo ต้องถามทีมที่เคยทำระบบร่วมนี้ก่อนเขียนโค้ด
  (ยังไม่มี pattern อ้างอิงเลยแม้แต่ทางอ้อม)

---

## 3. หมายเหตุเพิ่มเติม

- `api-request-family-internal/src/repository/abroad-repository.ts` มีการ `JOIN TABDB.RCODE`/
  `TABDB.CONSULE`/`TABDB.COUNTRY` ฝั่ง Oracle จริง — แต่นี่คือกรณี **enrich ข้อมูลที่บันทึกไว้แล้ว** (join ตอน
  read) ไม่ใช่ dropdown/lookup ตอนกรอกฟอร์ม เป็นคนละกรณีกับที่ web เรียกตรงใน `tabdb.ts` (ตรงกับที่
  `API-SPEC.md` §3 กลุ่มที่ 1 อธิบายไว้แล้ว)
- `web-request-family/app/api/marry.ts` เรียก `/api/gen/marry/v1/list/` ตรงเช่นกัน (ไม่ได้อยู่ในรายการ
  1.1.x ของศาลเจ้า แต่ยืนยัน pattern "web เรียกระบบร่วมตรงเอง" ใช้กว้างกว่าแค่ tabdb/docctl)
- รีโพ `web-request-family` ในเครื่องนี้มีแค่บรานช์ `develop`/`main`/`bm`/`feature/moi4` — **ไม่มีบรานช์ `sit`**
  ที่เอกสารอื่น (`CLAUDE.md`, `API-BUILD-HANDOFF.md`) ระบุว่าต้อง checkout เสมอ — ควรตรวจสอบกับทีมว่า
  บรานช์ `sit` ถูกลบ/เปลี่ยนชื่อไปแล้วหรือไม่ ก่อนอ้างอิงเอกสารอื่นที่พูดถึงบรานช์นี้ซ้ำ
