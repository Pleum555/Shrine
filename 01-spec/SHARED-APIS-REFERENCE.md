# SHARED-APIS-REFERENCE — คู่มืออ้างอิง "1.1 ระบบร่วม" สำหรับ Frontend

> เอกสารเสริมของ `API-SPEC.md` กลุ่มที่ 1 (API ที่มีอยู่แล้ว) — รวบรวมตัวอย่างโค้ดจริงจาก
> `web-request-family` (ต้นแบบ Nuxt ที่ implement เสร็จจริง) ให้ dev ฝั่ง frontend ของโปรเจกต์ศาลเจ้า
> ศึกษา pattern การเรียก "ระบบร่วม" ได้เร็วขึ้น โดยไม่ต้องไปไล่โค้ดเอง
> อัปเดตล่าสุด: 2026-11-06 (เพิ่ม §4 รูปภาพ → api-image / `@cdtlib/vuetify-scanner`) · แหล่งอ้างอิง: `web-request-family` (branch `develop` — ไม่มีบรานช์ `sit`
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

---

## 4. รูปภาพศาลเจ้า/ทรัพย์สิน — ระบบจัดเก็บเอกสารกลาง api-image ผ่าน `@cdtlib/vuetify-scanner`

> เพิ่ม 2026-11-06 — แทนโมดูล `2.5.1`–`2.5.4` (`/shrines/{shrineId}/images`) ที่ถอดออกจาก api-shrine แล้ว

**การเพิ่ม/แก้/ลบรูป หน้าจอไม่ต้องเรียก API รูปภาพเอง** — ใช้ component จากแพ็กเกจ `@cdtlib/vuetify-scanner` (แทน `@cdglib/lib-scanner` เดิม)
ซึ่งเรียก **api-image** ให้เอง · `api-shrine-app` ไม่มีเส้นเพิ่ม/แก้/ลบรูป

> **ยกเว้นการ "ดึงรูปไปแสดง" ในตารางทรัพย์สิน (PS-27)** — มีเส้น `2.5.1` `GET /shrines/{shrineId}/images?assetId=&fileId=`
> ที่ `api-shrine-app` เรียก **api-image-internal ตรง** (ข้าม api-image-app) แล้วคืน array เดียวกับ `GET /shrine` ด้านล่าง
> (ไม่มีรูป → `200 []` ไม่ใช่ `404`) · รายละเอียดดู `API-SPEC.md` หมายเหตุใต้ตารางโมดูล 2

| หัวข้อ | ค่า |
|---|---|
| Base URL (ผ่าน gateway) | `https://{{URL}}/api/civil-relational/image/v1` · ระบบศาลเจ้าใช้ `/:system` = **`shrine`** |
| ตาราง / ที่เก็บไฟล์ | `SHRINEDB.V4_SHRINE_IMG` · `/ers/data/Gen/IMG_SHRN/{shrineId}{fileId:03}.{ext}` (path เดิมของ MOI3) |
| ส่ง/รับไฟล์ | base64 เท่านั้น (ไม่ส่ง path ไฟล์ให้ client) · ผู้บันทึก (`ADD_EMP`) เติมจาก JWT ที่ api-image |
| หน้าจอที่ใช้ | PS-27 (dialog แสดงรูปทรัพย์สิน — **ดึงผ่าน `2.5.1` ของ api-shrine-app** ส่ง `assetId`), PS-33 (แท็บรูปภาพศาลเจ้า — `@cdtlib/vuetify-scanner` เรียก api-image เอง) |

| Method | Path | Input หลัก | ผลลัพธ์ |
|:--:|---|---|---|
| POST | `/shrine` | body: `shrineId`*, `assetId`, `imgType`, `imgDesc`, `fileName`, `fileExtension`, `base64`* | `201 { fileId }` |
| GET | `/shrine?shrineId=&assetId=&fileId=` | `shrineId`* · `assetId`/`fileId` กรองเพิ่ม | `200 [ { shrineId, fileId, fileName, imgType, imgDesc, assetId, fileExtension, base64 } ]` เรียง `IMG_TYPE, FILE_ID` · ไม่พบ → `404` |
| PUT | `/shrine?shrineId=&fileId=` | body: `{ assetId }` (แก้ได้แค่ทรัพย์สินที่ผูก ไม่เปลี่ยนไฟล์/ลักษณะภาพ) | `202` |
| DELETE | `/shrine?shrineId=&fileId=` | — (ลบเฉพาะแถว ไม่ลบไฟล์ — เหมือน MOI3) | `202` |

สเปกเต็ม: `IMAGE/API-IMAGE.xlsx` (ชีต `image`, `add_shrine`, `list_shrine`, `update_shrine`)

**ส่วนที่ api-shrine ยังแตะตาราง `V4_SHRINE_IMG` อยู่** (ไม่ได้ผ่าน api-image):
- `2.4.1` / `2.4.2` คืน `imageCount` (COUNT ต่อทรัพย์สิน) — ใช้ตัดสินใจแสดงปุ่ม "แสดงรูป" ใน PS-27 โดยไม่ต้องเรียก api-image ทุกแถว
- `2.2.8` เปลี่ยนเลขทะเบียนศาลเจ้า — ย้าย `SHRINE_ID` ของรูปภาพใน transaction เดียวกับตารางอื่น (api-image ไม่มีเส้นนี้)
