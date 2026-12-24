# API-SPEC — ระบบทะเบียนศาลเจ้า (สรุป)

> **เอกสารฉบับเต็มคือ `API-Spec_SHRINE_v1.xlsx`** — ไฟล์นี้เป็นสรุปสำหรับอ่านเร็วและ diff ใน git
> `openapi.yaml` สร้างจากแหล่งเดียวกัน (import เข้า Swagger / Postman ได้)
> อัปเดตล่าสุด: 2026-12-24 (เติม **หมู่ที่** ในที่ตั้ง: `2.2.1`/`2.9.1` `address` = `หมู่ที่ N ต.… อ.… จ.…` (หมู่ 00 ไม่แสดง · `2.9.1` เพิ่ม `จ.` ด้วย) ·
> `2.3.1`/`2.4.1`/`2.4.2` (และ `officers[]`/`assets[]` ใน `3.1.1`) เพิ่มฟิลด์ `moo` · `3.2.1` เพิ่ม `moo` ต่อแถว — ฝั่ง web ยังไม่ใช้ค่าใหม่ ไม่ต้องแก้) · 2026-12-14 (PS-02 โหมดค้นหา "สถานะการอนุมัติ / วันที่ยื่น" เรียก `3.4.1` — ผู้ไม่มีสิทธิ์ EMP_DB หลักที่ 33 เห็นเฉพาะคำขอของตนเอง ·
> แถวมี `isOwner` ไม่คืน PID ดู §6) · 2026-12-14 (การพิจารณาคำขอ: `3.4.1` รับตัวกรอง `officerPid`/`employeePid` จาก client แทนผูกกับ token ·
> เพิ่ม `3.4.3` นับจำนวนที่ค้างพิจารณา · `2.1.6` เปลี่ยนเป็น `PATCH /approvals` รับ **array** หลายคำขอในครั้งเดียว ดู §6) ·
> ก่อนหน้า 2026-11-27 (ย้ายการพิจารณาคำขอไประบบพิจารณาคำร้องกลาง web-approval-officer — เพิ่ม `3.4.1`/`3.4.2`
> และย้าย `2.1.6` ไป `/approvals`) · 2026-11-06 (ถอดโมดูล 2.5 รูปภาพ → ใช้ api-image)
> · เจ้าของเอกสาร: ทีม SA (Pleum)

---

## 1. ภาพรวม

| หัวข้อ | ค่า |
|---|---|
| จำนวน API ทั้งหมด | 63 เส้น |
| กลุ่มที่ 1 API ที่มีอยู่แล้ว | 8 เส้น |
| กลุ่มที่ 2 API เดิมที่ปรับปรุง | 44 เส้น |
| กลุ่มที่ 3 API พัฒนาใหม่ | 11 เส้น |
| Base URL (ผ่าน gateway) | `https://{{URL}}/api/civil-relational/shrine/v1` (production: `https://e-service4.bora.dopa.go.th/api/civil-relational/shrine/v1`) |
| Base URL เดิม (MOI3) | `https://iservices-ng.bora.dopa.go.th/api/gen/shrine/v1` |
| LAYOUT DATABASE | `Database/shrinedb.xlsx` (18 ตาราง / 396 คอลัมน์) |

**สถาปัตยกรรม**

```
[Browser] → web (Nuxt 4 SPA) → api-app (gateway: JWT/redis/permission/user-agent)
                                    └→ api-internal (business logic) → Oracle (SHRINEDB)
```
- web เรียก `/api/civil-relational/shrine/v1/...` แบบ relative · **ห้ามเรียก api-internal ตรง**
- ข้อมูลผู้ทำรายการ (`employeePid`, `officerPid`) ระบบเติมจาก JWT — ไม่รับจาก body
- Health check `GET /health/live` (204) และ `GET /health/ready` ไม่ต้องผ่าน authentication

---

## 2. รหัสผลลัพธ์มาตรฐาน

| Code | ความหมาย | รูปแบบ Response |
|:--:|---|---|
| 200 | ค้นหา / ปรับปรุงสำเร็จ | ข้อมูลตามที่ระบุในแต่ละ API |
| 201 | เพิ่มข้อมูลสำเร็จ | รหัสของรายการที่สร้าง เช่น `{ "shrineId": 7704005 }` |
| 204 | ลบสำเร็จ | ไม่มี body (ระบบเดิมตอบ 202) |
| 400 | ข้อมูลไม่ถูกต้อง / ไม่ครบ | `{ "errorMessage": "ข้อมูลไม่ถูกต้อง" }` — ตรวจด้วย Zod |
| 401 | ไม่ผ่านการเข้าสู่ระบบ | `{ "errorMessage": "ไม่มีสิทธิ์เข้าถึง" }` |
| 403 | ไม่มีสิทธิ์ใช้บริการ | `{ "errorMessage": "ถูกปฏิเสธการเข้าถึง" }` |
| 404 | ไม่พบข้อมูล | `{ "errorMessage": "ไม่พบข้อมูล" }` |
| 409 | ข้อมูลขัดแย้งกัน | เช่น `{ "errorMessage": "ทรัพย์สินยังไม่ได้กำหนดอัตราค่าเช่า" }` |
| 500 | ข้อผิดพลาดภายใน | `{ "errorMessage": "ข้อผิดพลาดภายในเซิร์ฟเวอร์" }` |

---

## 3. รายการ API ทั้งหมด

### กลุ่มที่ 1 — API ที่มีอยู่แล้ว (ใช้งานต่อได้)

> เป็น API ส่วนกลางของ BORA (`iservices-ng`) ที่มีอยู่แล้วและพร้อมใช้งานทันที — เอกสารนี้ระบุ URL ตามสัญญา
> ภายนอกที่มีอยู่ แต่ **`1.1.2`, `1.1.3`, `1.1.6`, `1.1.8` (tabdb/ORS/idcard) และครึ่งหนึ่งของ `1.1.7`
> (gendocctl) ให้ web เรียกตรงเองเป็นหลัก ไม่ผ่าน api-shrine เลย** เพราะ web + API ทั้งหมดอยู่หลัง gateway
> โดเมนเดียวกัน (ยืนยันจาก `web-request-family/app/api/{tabdb,docctl,population}.ts`) — มีแค่การ "ยืนยัน/
> persist เลขที่ docctl" ตอนบันทึกคำขอสำเร็จเท่านั้นที่ต้องทำฝั่ง `api-shrine-internal` (ในโมดูล `2.1` คำขอ)
> ดูรายละเอียดที่ REMARK ของแต่ละเส้นใน `API-Spec_SHRINE_v1.xlsx` และหัวข้อ 8 ใน
> `skills/scaffold-shrine-api-module/SKILL.md` ก่อนเขียนโค้ด (ดู `docs/02-plan/API-BUILD-HANDOFF.md` §1)

| เส้นที่ | ชื่อ API | Method | URL | หน้าจอที่ใช้ |
|---|---|:--:|---|---|
| `1.1.1` | ข้อมูลผู้ใช้งานที่เข้าสู่ระบบ (SSO Login Info) | GET | `/api/sso/login/v1/info` | PS-01, PS-15, PS-37 |
| `1.1.2`🌐 | ค้นหาสำนักทะเบียน (Rcode) | GET | `/api/tabdb/v1/rcode/` | PS-01, PS-04, PS-07, PS-21 |
| `1.1.3`🌐 | ค้นหาจังหวัด/อำเภอ/ตำบล (CATM) | GET | `/api/tabdb-desc/v1/catm/list/cc/{cc}` | PS-04, PS-07, PS-09, PS-16, PS-18, PS-20, PS-21, PS-25, PS-28, PS-38, PS-39, PS-40, PS-41, PS-42 |
| `1.1.4`🌐 | ค้นหาข้อมูลบุคคลจากเลขประจำตัวประชาชน (ORS) | GET | `/api/civil/cer-population/v1/population/{personalId}` | PS-04, PS-10, PS-25, PS-31 |
| `1.1.5`🌐 | ค้นหาข้อมูลบ้านจากเลขรหัสประจำบ้าน (ORS) | GET | `/api/ors/house/v1/{hid}` | PS-04, PS-07, PS-10, PS-21, PS-25 |
| `1.1.6`🌐 | ค้นหารหัสอาชีพ | GET | `/api/tabdb-desc/v1/occu/` | PS-04, PS-10, PS-25 |
| `1.1.7`🌐⚙️ | ขอเลขที่ใบคำร้อง (Document Control) | GET | `/api/gen/gendocctl/v1/{rcode}/5/0/0/` | PS-03, PS-19, PS-20 |
| `1.1.8`🌐 | ตรวจสอบบัตรประจำตัวประชาชน (Smart Card) | POST | `/api/idcard/ccs/v1/checkcard/checkcardbylaser/` | PS-04 |

> URL ในตารางคือสัญญาภายนอก (สำหรับอ้างอิง/mapping) — ของจริงต่างออกไปตามนี้:
>
> 🌐 = **web เรียกตรงเอง ไม่ผ่าน api-shrine** เพราะ web + API ทั้งหมดอยู่หลัง gateway โดเมนเดียวกัน
> (production คือ `e-service4.bora.dopa.go.th`) — ยืนยันจาก `web-request-family/app/api/{tabdb,docctl,population}.ts`
> เรียก `/api/...` แบบ relative ตรง ๆ · `1.1.2`/`1.1.3`/`1.1.6` เรียกที่ prefix กลาง `/api/tabdb/tabdb/v1/...`
> (ไม่ต้อง build repository ฝั่ง api-shrine-internal สำหรับ dropdown/lookup — Oracle JOIN ไปยัง schema
> `TABDB` ที่พบใน `api-request-family-internal` เป็นคนละกรณี ใช้เฉพาะตอน enrich ข้อมูลที่บันทึกไว้แล้ว) ·
> `1.1.4` แก้ไข 15/9/2026 เป็น endpoint จริงที่ยืนยันจาก `web-request-family/app/api/population.ts`
> (`getPop()`) แล้ว (endpoint เดิม `/api/ors/pop/v1/{pid}` ไม่ตรงกับที่เรียกจริง) · `1.1.5`/`1.1.8` ยังไม่มี
> ตัวอย่างโค้ดยืนยันที่ไหนเลย (ดูรายละเอียดที่ `docs/01-spec/SHARED-APIS-REFERENCE.md`)
>
> ⚙️ = `1.1.7` (gendocctl) มี **2 จังหวะเรียกคนละที่**: (1) ขอเลข preview — web เรียกตรงเองที่
> `GET https://{{URL}}/api/civil-relational/docctl/v1/next/{docPlace}/{docReg}/{docType}/{docTypeSub}`
> (แนะนำใช้แทนการ find-then-add/update เอง) (2) ยืนยัน/persist เลขจริงตอนบันทึกคำขอสำเร็จ — ต้องทำฝั่ง
> `api-shrine-internal` ในโมดูล `2.1` คำขอ (`POST /`, `PUT /{docPlace}/{docReg}/{docType}/{docTypeSub}`)
> — PK จริงคือ `(DOC_PLACE, DOC_REG, DOC_TYPE, DOC_TYPE_SUB)` ตรงกับลำดับ path segment · ยังต้องขอ SA/DBA
> ยืนยัน `docReg` ของศาลเจ้า (เอกสารเดิมระบุ 5) และรูปแบบเลขที่ `DOC_LASTDOCID` เพราะไฟล์อ้างอิงที่มี
> คำอธิบายภาษาไทยเสียหาย (เป็น `?` ทั้งหมด) อ่านไม่ได้ครบ

### กลุ่มที่ 2 — API เดิมที่ปรับปรุงเป็น RESTful

| เส้นที่ | ชื่อ API | Method | URL | หน้าจอที่ใช้ |
|---|---|:--:|---|---|
| `2.1.1` | เพิ่มข้อมูลคำขอ | POST | `/requests` | PS-03 |
| `2.1.2` | ค้นหารายละเอียดคำขอ | GET | `/requests/{requestRcode}/{requestId}` | PS-01, PS-02, PS-14 |
| `2.1.3` | ค้นหารายการคำขอ (ตามสถานะ) | GET | `/requests` | PS-02 |
| `2.1.4` | ปรับปรุงข้อมูลคำขอ | PUT | `/requests/{requestRcode}/{requestId}` | PS-03 |
| `2.1.5` | ส่งคำขอเพื่อพิจารณา | PATCH | `/requests/{requestRcode}/{requestId}/submission` | PS-03, PS-14 |
| `2.1.6`⚖️ | บันทึกผลการพิจารณาคำขอ (array — หลายคำขอในครั้งเดียว) | PATCH | `/approvals` | web-approval-officer (เดิม PS-14) |
| `2.1.7` | จำหน่าย/ยกเลิกคำขอ | PATCH | `/requests/{requestRcode}/{requestId}/cancellation` | PS-03 |
| `2.2.1` | ค้นหารายการศาลเจ้า | GET | `/shrines` | PS-05, PS-16, PS-17, PS-39, PS-42 |
| `2.2.2` | ค้นหารายละเอียดศาลเจ้า | GET | `/shrines/{shrineId}` | PS-05, PS-16, PS-17 |
| `2.2.3` | ขอเลขทะเบียนศาลเจ้าใหม่ | GET | `/shrines/next-id` | PS-03, PS-19, PS-20 |
| `2.2.4`★ | เพิ่มข้อมูลทะเบียนศาลเจ้า | POST | `/shrines` | PS-19, PS-20 |
| `2.2.5` | ปรับปรุงข้อมูลทะเบียนศาลเจ้า | PUT | `/shrines/{shrineId}` | PS-20 |
| `2.2.6` | ปรับปรุงสถานะศาลเจ้า | PATCH | `/shrines/{shrineId}/status` | PS-20 |
| `2.2.7` | ปรับปรุงยอดเงินยกมา | PATCH | `/shrines/{shrineId}/beginning-balance` | PS-18 |
| `2.2.8` | ปรับปรุงเลขทะเบียนศาลเจ้า | PATCH | `/shrines/{shrineId}/registration-number` | PS-18 |
| `2.2.9` | จำหน่ายทะเบียนศาลเจ้า | PATCH | `/shrines/{shrineId}/cancellation` | PS-20 |
| `2.3.1` | ค้นหารายชื่อผู้จัดการปกครอง/ผู้ตรวจตราสอดส่อง | GET | `/shrines/{shrineId}/officers` | PS-05, PS-11, PS-23, PS-24 |
| `2.3.2` | เพิ่มข้อมูลผู้จัดการปกครอง | POST | `/shrines/{shrineId}/officers` | PS-25 |
| `2.3.3` | ปรับปรุงข้อมูลผู้จัดการปกครอง | PUT | `/shrines/{shrineId}/officers/{officerId}` | PS-25 |
| `2.4.1` | ค้นหารายการทรัพย์สินของศาลเจ้า | GET | `/shrines/{shrineId}/assets` | PS-05, PS-12, PS-26, PS-27 |
| `2.4.2` | ค้นหารายละเอียดทรัพย์สิน | GET | `/shrines/{shrineId}/assets/{assetId}` | PS-28 |
| `2.4.3` | เพิ่มข้อมูลทรัพย์สิน | POST | `/shrines/{shrineId}/assets` | PS-28 |
| `2.4.4` | ปรับปรุงข้อมูลทรัพย์สิน | PUT | `/shrines/{shrineId}/assets/{assetId}` | PS-28 |
| `2.5.1` | ค้นหารูปภาพของศาลเจ้า/ทรัพย์สิน (อ่านอย่างเดียว) — gateway เรียก **api-image-internal ตรง** `GET /shrine` (ดูหมายเหตุด้านล่าง) | GET | `/shrines/{shrineId}/images` | PS-27 |
| ~~`2.5.2`–`2.5.4`~~ | ~~เพิ่ม/แก้ไข/ลบรูปภาพ~~ — **ถอดออก** ใช้ api-image ผ่าน `@cdtlib/vuetify-scanner` (ดูหมายเหตุด้านล่าง) | | | PS-27, PS-33 |
| `2.6.1` | ค้นหารายการเช่าของทรัพย์สิน | GET | `/assets/{assetId}/rentals` | PS-30 |
| `2.6.2` | ค้นหารายการเช่าทั้งหมดของศาลเจ้า | GET | `/shrines/{shrineId}/rentals` | PS-29, PS-30 |
| `2.6.3` | เพิ่มข้อมูลการเช่า | POST | `/assets/{assetId}/rentals` | PS-31 |
| `2.6.4` | ปรับปรุงข้อมูลการเช่า | PUT | `/assets/{assetId}/rentals/{rentalId}` | PS-31 |
| `2.6.5` | จำหน่ายข้อมูลการเช่า | PATCH | `/assets/{assetId}/rentals/{rentalId}/cancellation` | PS-31 |
| `2.7.1` | ค้นหาวัตถุประสงค์การเช่า | GET | `/rental-purposes` | PS-28, PS-34, PS-35, PS-36 |
| `2.7.2` | เพิ่มวัตถุประสงค์การเช่า | POST | `/rental-purposes` | PS-34 |
| `2.7.3` | ปรับปรุงวัตถุประสงค์การเช่า | PUT | `/rental-purposes/{purposeId}` | PS-34 |
| `2.7.4` | ค้นหาอัตราค่าเช่า | GET | `/rental-rates` | PS-35, PS-36 |
| `2.7.5` | เพิ่มอัตราค่าเช่า | POST | `/rental-rates` | PS-35 |
| `2.7.6` | ปรับปรุงอัตราค่าเช่า | PUT | `/rental-rates/{rateId}` | PS-35 |
| `2.7.7` | ค้นหาอัตราตามทำเล | GET | `/rental-sites` | PS-36 |
| `2.7.8` | เพิ่มทำเล | POST | `/rental-sites` | PS-36 |
| `2.7.9` | ปรับปรุงทำเล | PUT | `/rental-sites/{siteId}` | PS-36 |
| `2.7.10` | ค้นหาอายุสัญญาเช่า | GET | `/rental-ages` | PS-31 |
| `2.8.1` | ค้นหารายการบัญชีรายรับ-รายจ่าย | GET | `/shrines/{shrineId}/account-entries` | PS-13, PS-32 |
| `2.8.2` | เพิ่มรายการบัญชีรายรับ-รายจ่าย | POST | `/shrines/{shrineId}/account-entries` | PS-32 |
| `2.8.3` | ปรับปรุงรายการบัญชีรายรับ-รายจ่าย | PUT | `/shrines/{shrineId}/account-entries/{submitId}` | PS-32 |
| `2.9.1` | ค้นหารายการศาลเจ้าดีเด่น | GET | `/rewards` | PS-42 |
| `2.9.2` | บันทึกรายการศาลเจ้าดีเด่น | POST | `/rewards` | PS-42 |

> 🖼️ **รูปภาพศาลเจ้า/ทรัพย์สิน (เดิม `2.5.1`–`2.5.4`) ถอดออกจาก api-shrine แล้ว** (06/11/2569) — ใช้ระบบจัดเก็บ
> เอกสารกลาง **api-image** (`https://{{URL}}/api/civil-relational/image/v1/shrine`, ตาราง `SHRINEDB.V4_SHRINE_IMG`)
> และฝั่ง web ใช้ component จาก **`@cdtlib/vuetify-scanner`** ซึ่งเรียก api-image ให้เอง — เพิ่ม/แก้/ลบรูป FE ไม่ต้องเรียก API รูปภาพเอง
> (ดู `SHARED-APIS-REFERENCE.md` §4) · api-shrine ยังแตะ `V4_SHRINE_IMG` แค่ 2 จุด: `imageCount` (COUNT) ใน
> `2.4.1`/`2.4.2` และการย้าย `SHRINE_ID` ของรูปตอนเปลี่ยนเลขทะเบียนใน `2.2.8`
>
> 🖼️ **`2.5.1` คืนกลับมา (อ่านอย่างเดียว)** (02/12/2569) — ตารางทรัพย์สิน (PS-27) ยังต้องดึงข้อมูลรูปไปแสดง จึงให้
> `api-shrine-app` เรียก **api-image-internal ตรง** (`GET {INTERNAL_API_IMAGE_URL}/shrine?shrineId=&assetId=&fileId=`
> ข้าม api-image-app · ต้องมี `User-Agent: Project 4/...` ซึ่ง `AxiosUtil` ใส่ให้แล้ว · ไม่ต้องส่ง JWT/`addEmp` เพราะอ่านอย่างเดียว):
> - Request: `GET /shrines/{shrineId}/images?assetId=&fileId=` (`assetId` 0–99999999, `fileId` 1–999 — ทั้งคู่ optional)
> - Response `200`: `[ { shrineId, fileId, fileName, imgType, imgDesc, assetId, fileExtension, base64 } ]` เรียง `IMG_TYPE, FILE_ID`
>   (`base64` เป็น `null` ถ้าไฟล์จริงหาย) · **ไม่มีรูป → `200 []`** (api-image ตอบ `404` แต่ gateway แปลงเป็น list ว่าง)
> - api-image ไม่มี filter `imgType`/count — ให้กรองที่ web และใช้ `imageCount` ของ `2.4.1` ตัดสินว่าจะเรียกหรือไม่ · ส่ง `assetId` ทุกครั้ง
>   เพราะ response แนบ base64 ของทุกรูปที่ตรงเงื่อนไข · timeout ของ instance นี้ `INTERNAL_API_IMAGE_TIMEOUT` (default 15000ms)
> - `2.5.2`–`2.5.4` ยังถอดออกตามเดิม
> - sync แล้ว: `API-Spec_SHRINE_v1.xlsx` v1.3 (ชีตใหม่ `2.5_รูปภาพ`, `API_List`, `Mapping_Old_New`, `Screen_API_Matrix`, Cover/Revision), `openapi.yaml` · ยอดรวม 61 → 62 เส้น
> - ปรับแล้วเช่นกัน: `Program-Spec_SHRINE_v1.docx` v1.3 (PS-27 อ้าง `2.5.1`), `TASK-BACKLOG_SHRINE_v1.xlsx` (BE-10), `Screen-API-Map_SHRINE_DRAFT.html` (generate ใหม่), Postman collection

> ★ = **`2.2.4` แก้ไข 2026-09-10 — รองรับ "สร้างศาลเจ้าใหม่แบบส่งทีเดียว"** ตามคำขอ SA เพื่อลดความเสี่ยง
> ข้อมูลหายจากพฤติกรรมเดิม (ระบบเก่า GEN-CHECK-SHRINE ต้องกดบันทึกแยกทีละแท็บ — ศาลเจ้า/ผู้จัดการปกครอง/
> ทรัพย์สิน/สัญญาเช่า — ถ้าไม่กดบันทึกครบทุกแท็บ ข้อมูลแท็บที่ยังไม่กดหายไปเลย ไม่มี guard ป้องกัน) —
> **เฉพาะตอนสร้างศาลเจ้าใหม่ครั้งแรกที่ PS-19 เท่านั้น** (ไม่กระทบการแก้ไขศาลเจ้าที่มีอยู่แล้ว ซึ่งยังคง
> บันทึกแยกทีละรายการเหมือนเดิมผ่าน `2.2.5`/`2.3.2`/`2.4.3`/`2.6.3`):
>
> - payload ของ `POST /shrines` ขยายให้แนบ `officers[]` (0..n) และ `assets[]` (0..n, แต่ละชิ้นซ้อน
>   `rentals[]` ได้อีกชั้น 0..n) เข้ามาพร้อมกันได้ — ทั้งหมด optional หากไม่แนบมาก็ทำงานเหมือนเดิม (สร้าง
>   เฉพาะศาลเจ้า)
> - ฝั่ง service insert ต่อเนื่องกันตามลำดับ (ศาลเจ้า → ผู้จัดการปกครองแต่ละคน → ทรัพย์สินแต่ละชิ้น →
>   สัญญาเช่าใต้ทรัพย์สินนั้น) ทั้งหมดอยู่ใน **ทรานแซกชันเดียว แบบ all-or-nothing** (รูปแบบเดียวกับ `2.1.1`
>   ที่ทำอยู่แล้วสำหรับฝั่งคำขอ) — พังจุดใดจุดหนึ่ง (เช่น เลขทะเบียนซ้ำ, หรือทรัพย์สินอ้าง `purposeId`/`rate`/
>   `siteId` ที่ไม่มีจริง) จะ **rollback ทั้งหมด ไม่มีข้อมูลค้างครึ่งเดียว**
> - response เมื่อพังจะระบุ `failedStep` เป็น path บอกตำแหน่งที่พัง เช่น `"assets[1].rentals[0]"` พร้อม
>   `errorMessage`/`failedField` เพื่อให้ frontend สลับไปแท็บ/เลื่อนไปแถวที่ผิดให้ผู้ใช้แก้ได้ทันที แม้ข้อมูล
>   จะถูก rollback ไปแล้วก็ตาม (ดูตัวอย่าง payload ทั้งสำเร็จ/ผิดพลาดใน `API-Spec_SHRINE_v1.xlsx` เส้น `2.2.4`)
> - `rentals[]` ที่แนบมาต้องอ้างอิง `purposeId`/`rate`/`siteId` ที่ **มีอยู่แล้ว** เท่านั้น (มาจาก `3.1.3` ที่
>   หน้าจอโหลดมาก่อนแล้ว) — ห้ามสร้างวัตถุประสงค์/อัตรา/ทำเลใหม่ผ่านเส้นนี้ (ยังต้องไปที่ `2.7.x`/PS-34…36
>   ตามเดิม เพราะเป็น master data ใช้ร่วมกันทุกศาลเจ้า)
> - เอกสารหน้าจอที่เกี่ยวข้อง: `Program-Spec_SHRINE_v1.docx` PS-19 (ปุ่มบันทึกเดียวท้ายสุดแทนปุ่มแยกทีละแท็บ
>   เฉพาะโหมดสร้างใหม่) และ `WORKFLOW.md` Flow 5

> ⚖️ = **`2.1.6` แก้ไข 2026-11-27 — ย้ายไปให้ระบบพิจารณาคำร้องกลาง (web-approval-officer) เรียก** แทนหน้าจอ PS-14
> (path เดิม `/requests/{requestRcode}/{requestId}/result` ถูกถอดออก) · **2026-12-14 เปลี่ยนเป็น `PATCH /approvals` body เป็น array**
> (เดิม `PATCH /approvals/{requestRcode}/{requestId}` ทีละรายการ — ถอดออกแล้ว) รายละเอียดทั้งหมดดู §6
>
> - **body = array 1–20 รายการ** `[{ "requestRcode", "requestId", "decision", "remark"? }, …]` — คำขอเดียวกันซ้ำในชุด → `400`
> - ทำทีละรายการตามลำดับ **แต่ละรายการ commit แยกกัน** (ไม่ใช่ all-or-nothing) ตอบ `200`
>   `{ total, succeeded, failed, results[] }` — รายการที่ไม่สำเร็จมี `status` (404/409/500) + `errorCode` (`ALREADY_DECIDED`) +
>   `errorMessage` โดยไม่ทำให้รายการอื่นล้ม · `rejected` ไม่มี `remark` → `400` ทั้งชุด (`REMARK_REQUIRED`)
> - `requestRcode` ทุกรายการต้องเป็นสำนักทะเบียนของผู้ใช้ — ผิดแม้รายการเดียว → `403` ทั้งชุด (ไม่บันทึกบางส่วน)
> - ผู้พิจารณา (`ADD_OFFICER`/ชื่อ/ตำแหน่ง) เป็นคนเดียวกันทุกรายการ มาจาก token เหมือนเดิม
>
> - body เหลือ `decision` (`approved`/`rejected`) + `remark` (≤ 1000 → `REJECT_REASON` บังคับเมื่อ `rejected`) ·
>   ไม่รับ `approveNo`/`approveDate`/`approveReqDate`/`approveFlname`/`approvePosition` จาก client แล้ว
> - lock แถว (`SELECT … FOR UPDATE WAIT 3`) แล้วตรวจ `REC_STATUS = 2` และ `CANCEL_CODE = 0` ก่อนบันทึก ไม่ผ่าน →
>   `409 { errorMessage, errorCode: "ALREADY_DECIDED" }` (กันอนุมัติซ้ำ/ออกเลขทะเบียนซ้ำ)
> - ที่เกี่ยวข้อง: `2.1.2` คืนเพิ่ม `officerName`, `officerPosition`, `commentFromAA`, `approveReqDate` (PS-14
>   แสดงผลพิจารณาแบบอ่านอย่างเดียว) · `2.1.1` server เติม `EMP_NAME` (ชื่อเจ้าหน้าที่ผู้รับคำขอ) จาก token
> - **ใบเสร็จค่าธรรมเนียม (2026-12-16 — GEN_RECEIPT):** `2.1.1` เมื่อ `newShrineReg.feeCase = 1` (เก็บค่าธรรมเนียม) ต้องส่ง `receipt`
>   (`receiptFee` > 0 และไม่เกิน 9,999.99 · `receiptDetail`/`remark`/`rqName`/`receiptPosition` ไม่บังคับ) · `feeCase` อื่น (0/2) **ห้ามส่ง `receipt`** → `400`
>   server insert `WFAMLY.V4_GEN_RECEIPT` ในทรานแซกชันเดียวกับคำขอ (ล้มเหลว rollback ทั้งหมด): `DOC_REG=5`, `RECEIPT_TYPE=1`,
>   `RCODE_BRANCH="0001"`, `RQ_RCODE`=requestRcode, `RQ_ID`=requestId, เลขใบเสร็จ = MAX(`RECEIPT_DOCID`)+1 ต่อปีงบประมาณ (เริ่มปีใหม่ 1 ต.ค.),
>   ผู้รับเงิน = `empPersonalId`/`empName` จาก token, `RQ_NAME` ไม่ส่ง = ชื่อ-สกุลผู้ยื่นคำขอ · ค่าตอนสร้าง `REC_STATUS=1`, `SEND_FLAG=0` (รอพิจารณา), `CANCEL_CODE=0`
>   · `2.1.6` (บันทึกผล): ตั้ง `SEND_FLAG=1` (ผ่านการพิจารณาแล้ว) และถ้า **ไม่อนุมัติ** ตั้ง `CANCEL_CODE=98` (ปรับคำขอเป็นไม่อนุมัติ → ใบเสร็จถูกยกเลิก) · `2.1.7` (จำหน่าย): ตั้ง `CANCEL_CODE` ตามคำขอ
>   — ทั้งสองแก้เฉพาะใบเสร็จที่ `SEND_FLAG` เป็น 0/1 (ตรง api-request-family) · ต้องขอสิทธิ์ DBA: `INSERT/SELECT/UPDATE` บน `WFAMLY.V4_GEN_RECEIPT`

### กลุ่มที่ 3 — API พัฒนาใหม่

| เส้นที่ | ชื่อ API | Method | URL | หน้าจอที่ใช้ |
|---|---|:--:|---|---|
| `3.1.1` | ดึงข้อมูลศาลเจ้าแบบรวม (Shrine Summary) | GET | `/shrines/{shrineId}/summary` | PS-16, PS-19 |
| `3.1.2` | ตรวจสอบความพร้อมให้เช่าของทรัพย์สิน | GET | `/assets/{assetId}/rental-eligibility` | PS-29, PS-30, PS-31 |
| `3.1.3` | ดึงตารางรหัสการเช่าแบบลำดับชั้น (Cascade) | GET | `/rental-config` | PS-30, PS-31, PS-36 |
| `3.2.1` | รายงานสารบัญศาลเจ้า | GET | `/reports/shrine-index` | PS-38 |
| `3.2.2` | รายงานทะเบียนทรัพย์สิน | GET | `/reports/asset-register` | PS-39 |
| `3.2.3` | รายงานรายการส่งเก็บกรม | GET | `/reports/acc-submission` | PS-40 |
| `3.2.4` | รายงานบัญชีรายรับ-รายจ่าย | GET | `/reports/acc-detail` | PS-41 |
| `3.3.1` | ตรวจสอบสถานะระบบ (Health Check) | GET | `/health/live` | - |
| `3.4.1` | รายการคำขอสำหรับพิจารณา (ระบบพิจารณาคำร้องกลาง) | GET | `/approvals` | web-approval-officer, PS-02 (โหมดสถานะการอนุมัติ / วันที่ยื่น) |
| `3.4.2` | รายละเอียดคำขอสำหรับพิจารณา (ระบบพิจารณาคำร้องกลาง) | GET | `/approvals/{requestRcode}/{requestId}` | web-approval-officer |
| `3.4.3` | จำนวนคำขอสำหรับพิจารณาที่ค้างอยู่ (ระบบพิจารณาคำร้องกลาง) | GET | `/approvals/count` | web-approval-officer |

---

## 4. ตารางเทียบ API เดิม → API ใหม่

เฉพาะกลุ่มที่ 2 และ 3 ที่มีการเปลี่ยนแปลงจากระบบเดิม

| เส้นที่ | API เดิม (MOI3) | API ใหม่ | สิ่งที่ปรับปรุง |
|---|---|---|---|
| `2.1.1` | `POST /reqshr/` | `POST /requests` | เดิมไม่มี validate ฝั่ง service → ใหม่ validate ด้วย Zod schema, employeePid เติมจาก JWT (ไม่รับจาก body) · (v1.2) `EMP_NAME` ชื่อเจ้าหน้าที่ผู้รับคำขอเติมจาก token เช่นกัน · (2026-12-16) `feeCase=1` → รับ `receipt` และ insert ใบเสร็จ GEN_RECEIPT (DOC_REG=5) |
| `2.1.2` | `GET /reqshr/{rqRcode}/{rqId}?action=1` | `GET /requests/{requestRcode}/{requestId}` | ตัด ?action=1 ออก (GET รายการเดียวไม่ต้องมี action) · (v1.2) คืนเพิ่ม `officerName`, `officerPosition`, `commentFromAA`, `approveReqDate` ให้ PS-14 แสดงผลพิจารณา |
| `2.1.3` | `GET /reqshr/list/{rqRcode}?action=1&recordStatus={recordStatus}` | `GET /requests` | รวม list + filter เป็นเส้นเดียว, เพิ่ม paginate (page/pageSize) ป้องกันดึงข้อมูลทั้งหมด |
| `2.1.4` | `PUT /reqshr/{rqRcode}/{rqId}?action=1` | `PUT /requests/{requestRcode}/{requestId}` | ตัด ?action=1 — PUT = ปรับปรุงข้อมูลทั้งก้อนอยู่แล้ว · รองรับแทนที่ลูกของคำขอ (ลบแล้ว insert ใหม่) เหมือนเช่า3 |
| `2.1.5` | `PUT /reqshr/{rqRcode}/{rqId}?action=2` | `PATCH /requests/{requestRcode}/{requestId}/submission` | แยกเป็น sub-resource /submission แทน ?action=2 → อ่านโค้ดรู้เจตนาทันที และตรวจสิทธิ์แยกได้ |
| `2.1.6` | `PUT /reqshr/{rqRcode}/{rqId}?action=3 · PUT /{rqRcode}/{rqId}?action=3 (shrine)` | `PATCH /approvals` (body เป็น array) | รวม 2 เส้นเดิม (reqshr action=3 + shrine action=3) เป็นเส้นเดียว และใช้ field decision แทนตัวเลข status · (v1.2) ย้ายมาไว้ใต้ `/approvals` ให้ระบบพิจารณาคำร้องกลางเรียกแทน PS-14 · (v1.3 — 2026-12-14) รับ **array 1–20 รายการ** (แต่ละรายการมี requestRcode+requestId) ไม่ต้องวนยิงทีละคำขอ · ต่อรายการเหลือ decision + remark ส่วนผู้พิจารณา/ตำแหน่ง/วันที่ server เติมจาก token · lock แถวแล้วตรวจสถานะก่อนบันทึก (ไม่ใช่ 2 หรือถูกจำหน่าย → ผลรายรายการ `409 ALREADY_DECIDED`) · แต่ละรายการ commit แยก ตอบผลรายรายการ |
| `2.1.7` | `PUT /reqshr/{rqRcode}/{rqId}?action=99 (สนท.) · ?action=90 (ส่วนกลาง)` | `PATCH /requests/{requestRcode}/{requestId}/cancellation` | รวม action=90/99 เป็นเส้นเดียว ใช้ field source แยกผู้จำหน่าย + ตรวจสิทธิ์ที่ middleware (source=center ต้องมีสิทธิ์ส่วนกลาง) |
| `2.2.1` | `GET /list?action=1&shrineCC={cc}&shrineAA={aa} · GET /list?shrineName={name}` | `GET /shrines` | รวม 3 เส้นค้นหาเดิม (ตามจังหวัด/อำเภอ, ตามชื่อ, list ทั้งหมด) เป็นเส้นเดียวด้วย query filter + เพิ่ม paginate · ★ 2026-12-24 `address` เติม **หมู่ที่** นำหน้า: `หมู่ที่ N ต.… อ.… จ.…` (N จาก 2 หลักท้ายของ `SHRINE_CATM` ตัดเลข 0 นำหน้า · หมู่ `00` ไม่แสดง) — web ปัจจุบันไม่แสดงหมู่ (ตัดออกตอนเรียงลำดับ legacy) ไม่ต้องแก้ |
| `2.2.2` | `GET /{shrineId}?action=1` | `GET /shrines/{shrineId}` | ตัด ?action=1 |
| `2.2.3` | `GET /newShrineId?rqRcode={rqRcode}` | `GET /shrines/next-id` | ย้ายเป็น sub-resource ของ /shrines และเปลี่ยนชื่อให้สื่อความหมาย · **รูปแบบเลขทะเบียนคงเดิม: `requestRcode` (4 หลัก) + running 3 หลัก = 7 หลัก** (เช่น `7704001`) เพื่อให้ต่อเนื่องกับข้อมูลเดิม — ยืนยันกับ SA 11/09/2569 · running เต็มตอบ `409` |
| `2.2.4` | `POST /` | `POST /shrines` | ตรวจ duplicate SHRINE_ID → 409 (เดิมไม่ตรวจ), employeePid/officerPid เติมจาก JWT · ★ ขยาย payload รองรับแนบ `officers[]`/`assets[]`/`assets[].rentals[]` มาพร้อมกันตอนสร้างศาลเจ้าใหม่ (PS-19) — ดูหมายเหตุ ★ ด้านบน |
| `2.2.5` | `PUT /{shrineId}?action=1` | `PUT /shrines/{shrineId}` | ตัด ?action=1 |
| `2.2.6` | `PUT /{shrineId}?action=2` | `PATCH /shrines/{shrineId}/status` | แยกเป็น sub-resource /status แทน ?action=2 |
| `2.2.7` | `PUT /{shrineId}?action=3` | `PATCH /shrines/{shrineId}/beginning-balance` | แยกเป็น sub-resource /beginning-balance แทน ?action=3 |
| `2.2.8` | `PUT /{shrineId}?action=4` | `PATCH /shrines/{shrineId}/registration-number` | แยกเป็น sub-resource + ตรวจเลขใหม่ซ้ำ → 409 (เดิมไม่ตรวจ) |
| `2.2.9` | `PUT /{shrineId}?action=90 (ส่วนกลาง) · ?action=99 (สนท.)` | `PATCH /shrines/{shrineId}/cancellation` | รวม action=90/99 เป็นเส้นเดียว ใช้ field source แยกผู้จำหน่าย |
| `2.3.1` | `GET /officer/{shrineId}?action=1` | `GET /shrines/{shrineId}/officers` | nested ใต้ /shrines + ตัด ?action=1 + เพิ่ม query `recordStatus` กรองสถานะ · เพิ่มฟิลด์ที่ตกหล่นจากตารางในสเปกรอบแรก (11/09/2569): `officerType`, `telNo`, `withdrawDesc`, `recordStatusNote`, `updateDate` · ศาลเจ้าไม่มีอยู่จริง → `404` แต่ศาลเจ้าที่ยังไม่มีผู้จัดการปกครอง → `[]` · ★ join ตารางรหัส TABDB (ตามเช่า3) คืนคำอธิบายเพิ่ม: `titleDesc`, `titleSex`, `nationalityDesc`, `raceDesc`, `occupationDesc`, `thanonDesc`, `trokDesc`, `soiDesc`, `tambolDesc`, `amphurDesc`, `provinceDesc` (ใช้ซ้ำใน `officers[]` ของ 3.1.1) · ★ 2026-12-24 เพิ่ม `moo` (หมู่ที่จาก `catm` เช่น `"3"` · หมู่ `00`/ไม่มี → `""`) ใช้ซ้ำใน `officers[]` ของ 3.1.1 |
| `2.3.2` | `POST /officer/{shrineId}` | `POST /shrines/{shrineId}/officers` | OFFICER_ID ให้ระบบ gen ต่อท้าย (เดิมให้ client ส่ง) |
| `2.3.3` | `PUT /officer/{shrineId}/{officerId}` | `PUT /shrines/{shrineId}/officers/{officerId}` | - · ★ บังคับกฎ PS-25 ข้อ 9 ที่ server: `recordStatus=4` (ถอดถอน) ต้องมี `withdrawDesc` · `recordStatus=9` (อื่น ๆ) ต้องมี `recordStatusNote` มิฉะนั้น `400` พร้อม `failedField` (ระบบเดิมบังคับที่หน้าจอเท่านั้น) |
| `2.4.1` | `GET /asset/{shrineId} · GET /asset/{shrineId}?action=2&rqRcode={r}&rqId={i}` | `GET /shrines/{shrineId}/assets` | รวม 2 เส้นเดิมเป็นเส้นเดียว (ใช้ query requestRcode/requestId แทน action=2) + เพิ่ม rentable บอกความพร้อมให้เช่า · ★ `rentable` คำนวณจากกฎธุรกิจข้อ 1 (ประเภททรัพย์สินต้องตั้ง วัตถุประสงค์ → อัตรา → ทำเล ครบ โดย `TAB_PURPOSE.GROUD_TYPE` ใช้ code ชุดเดียวกับ `ASSET_TYPE`) ตรรกะเดียวกับ `3.1.2` · ★ 2026-12-24 เพิ่ม `moo` (หมู่ที่จาก `assetCatm` เช่น `"3"` · หมู่ `00`/ไม่มี → `""`) |
| `2.4.2` | `(ไม่มี — เดิมต้องดึงทั้ง list แล้วหาใน client)` | `GET /shrines/{shrineId}/assets/{assetId}` | เส้นใหม่: ดึงทรัพย์สินรายการเดียว ลดการโหลด list ทั้งหมด · คืน `rentable`/`imageCount` เหมือน 2.4.1 · ไม่พ่วง `images[]` แล้ว (รูปภาพดึงผ่าน api-image) · ★ 2026-12-24 เพิ่ม `moo` เช่นเดียวกับ `2.4.1` |
| `2.4.3` | `POST /asset/{shrineId}` | `POST /shrines/{shrineId}/assets` | ASSET_ID ให้ระบบ gen (เดิม client ส่ง) + validate ประเภททรัพย์สิน |
| `2.4.4` | `PUT /asset/{shrineId}/{assetId}` | `PUT /shrines/{shrineId}/assets/{assetId}` | - |
| `2.5.1` | `GET /shrimg/list?action=1&shrineId={shrineId}` | `GET /shrines/{shrineId}/images?assetId=&fileId=` | เส้นใหม่แบบ read-through: gateway เรียก api-image-internal ตรง `GET /shrine` (ข้าม api-image-app) เพื่อดึงรูปไปแสดงในตารางทรัพย์สิน PS-27 · ไม่มีรูป → `200 []` |
| (api-image) | `POST /shrimg` · `PUT /shrimg/{shrineId}/{fileId}` · `DELETE /shrimg/{shrineId}/{fileId}` | `GET\|POST\|PUT\|DELETE https://{{URL}}/api/civil-relational/image/v1/shrine` | ย้ายไประบบจัดเก็บเอกสารกลาง api-image (ตาราง `SHRINEDB.V4_SHRINE_IMG`, ไฟล์ `/ers/data/Gen/IMG_SHRN/`) — web เรียกผ่าน `@cdtlib/vuetify-scanner` ไม่เรียกเอง · ไม่นับรวมใน 62 เส้นของศาลเจ้า |
| `2.6.1` | `GET /rental/{assetId}` | `GET /assets/{assetId}/rentals` | - |
| `2.6.2` | `GET /rental/{shrineId}?action=2` | `GET /shrines/{shrineId}/rentals` | แยก path ให้ชัดว่าค้นด้วย shrineId (เดิมใช้ path เดียวกับ assetId ต่างกันแค่ action=2 → สับสนและ error ง่าย) |
| `2.6.3` | `POST /rental/{assetId}` | `POST /assets/{assetId}/rentals` | ★ เพิ่มการตรวจกฎธุรกิจ: ทรัพย์สินต้องมี PURPOSE_ID + RATE + SITE_ID ครบก่อน มิฉะนั้นตอบ 409 (ระบบเดิมไม่ตรวจ ทำให้มีสัญญาที่ข้อมูลไม่ครบ) |
| `2.6.4` | `PUT /rental/{assetId}/{rentalId}?action=1` | `PUT /assets/{assetId}/rentals/{rentalId}` | ตัด ?action=1 |
| `2.6.5` | `PUT /rental/{assetId}/{rentalId}?action=2` | `PATCH /assets/{assetId}/rentals/{rentalId}/cancellation` | แยกเป็น sub-resource /cancellation แทน ?action=2 |
| `2.7.1` | `GET /purpose?groudType={groudType}` | `GET /rental-purposes` | แก้ชื่อ query ที่พิมพ์ผิดในระบบเดิม groudType → groupType (คงชื่อคอลัมน์ DB เดิมไว้) · groupType=99 = ทุกประเภท |
| `2.7.2` | `POST /insert_purpose` | `POST /rental-purposes` | เปลี่ยนจากชื่อกริยา /insert_purpose เป็น POST /rental-purposes (resource-oriented) |
| `2.7.3` | `PUT /update_purpose/{purposeId}` | `PUT /rental-purposes/{purposeId}` | เปลี่ยนจาก /update_purpose/{id} เป็น PUT /rental-purposes/{id} |
| `2.7.4` | `GET /rate?purposeId={purposeId}` | `GET /rental-rates` | - |
| `2.7.5` | `POST /insert_rate` | `POST /rental-rates` | เปลี่ยนจาก /insert_rate เป็น POST /rental-rates + validate startRate <= endRate |
| `2.7.6` | `PUT /update_rate/{rateId}` | `PUT /rental-rates/{rateId}` | - |
| `2.7.7` | `GET /site?rateId={rateId}` | `GET /rental-sites` | - |
| `2.7.8` | `POST /insert_site` | `POST /rental-sites` | เปลี่ยนจาก /insert_site เป็น POST /rental-sites |
| `2.7.9` | `PUT /update_site/{siteId}` | `PUT /rental-sites/{siteId}` | - |
| `2.7.10` | `GET /rental-age` | `GET /rental-ages` | เปลี่ยนเป็นพหูพจน์ให้สอดคล้องกับ resource อื่น |
| `2.8.1` | `GET /accountDetail/{shrineId}?action=1` | `GET /shrines/{shrineId}/account-entries` | nested ใต้ /shrines + ตัด action=1 + เพิ่ม filter ปี/เดือน (เดิมดึงทุกรายการมากรองใน client) |
| `2.8.2` | `POST /accountDetail/{shrineId}` | `POST /shrines/{shrineId}/account-entries` | - |
| `2.8.3` | `PUT /accountDetail/{submitId}?action=1` | `PUT /shrines/{shrineId}/account-entries/{submitId}` | เพิ่ม shrineId ใน path (เดิมมีแต่ submitId → ตรวจสิทธิ์ข้ามศาลเจ้าไม่ได้) + ตัด action=1 |
| `2.9.1` | `GET /reward/{announceYear}` | `GET /rewards` | ย้ายปีจาก path เป็น query + เพิ่ม filter จังหวัด + join ชื่อศาลเจ้ามาให้ (เดิม client ต้องหาเอง) · ★ 2026-12-24 `address` เปลี่ยนจาก `ต.… อ.…` เป็น `หมู่ที่ N ต.… อ.… จ.…` (เติมหมู่ที่และจังหวัด · หมู่ `00` ไม่แสดง) |
| `2.9.2` | `POST /reward/{announceYear}` | `POST /rewards` | ย้ายปีเข้า body (บันทึกหลายรายการในครั้งเดียว) + validate shrineId != 0 ด้วย Zod (เดิม validate ใน controller ด้วย for-loop) · คงพฤติกรรมเดิม: ลบทั้งปีแล้ว insert ใหม่ |
| `3.1.1` | `(เดิมเรียก 5 เส้น: /{shrineId}?action=1 · /officer/{id}?action=1 · /asset/{id} · /rental/{id}?action=2 · /accountDetail/{id}?action=1)` | `GET /shrines/{shrineId}/summary` | ★ รวม 5 API call ของหน้าค้นหา/แก้ไข (searchAndEdit.vue) ให้เหลือ 1 call → ลดเวลาโหลดหน้าจอและภาระ DB |
| `3.1.2` | `(ไม่มี — ระบบเดิมไม่ตรวจ ทำให้บันทึกสัญญาที่ข้อมูลไม่ครบได้)` | `GET /assets/{assetId}/rental-eligibility` | ★ เส้นใหม่ตามกฎธุรกิจ: ทรัพย์สินต้องกำหนด วัตถุประสงค์ + อัตรา + ทำเล ครบก่อนจึงเช่าได้ · ใช้เปิด/ปิดปุ่ม "บันทึก" สัญญาเช่าบนหน้าจอ |
| `3.1.3` | `(เดิมเรียก 3-4 เส้นต่อเนื่อง: /purpose → /rate → /site → /rental-age)` | `GET /rental-config` | ★ รวม purpose + rate + site + rentalAge เป็นโครงสร้างซ้อนใน 1 call → หน้าจอสัญญาเช่าไม่ต้องยิง API ทุกครั้งที่เปลี่ยน dropdown |
| `3.2.1` | `GET /list?action=1&shrineCC={cc}&shrineAA=0 (ใช้ API ค้นหาทั่วไปมาทำรายงาน)` | `GET /reports/shrine-index` | แยกเส้นรายงานออกจาก API ค้นหา → คืนเฉพาะคอลัมน์ที่รายงานใช้ เรียงลำดับพร้อมพิมพ์ และรองรับ format=pdf · ★ 2026-12-24 เพิ่ม `moo` ต่อแถว (หมู่ที่ของศาลเจ้า · `""` ถ้าไม่มี) — ชื่อฟิลด์เดิมไม่เปลี่ยน |
| `3.2.2` | `GET /asset/{shrineId} (ใช้ API ค้นหามาทำรายงาน + คำนวณผลรวมใน client)` | `GET /reports/asset-register` | คำนวณผลรวมเนื้อที่/มูลค่าที่ฝั่ง server (เดิมคำนวณใน Vue ทำให้ผลรวมไม่ตรงเมื่อแบ่งหน้า) |
| `3.2.3` | `(หน้าจอเดิมมีแต่ไม่ทำงาน — getListsShrine() return ก่อนเรียก API)` | `GET /reports/acc-submission` | ★ พัฒนาใหม่ให้ใช้งานได้จริง (ระบบเดิมเป็นหน้าเปล่า ไม่มีการเรียก API และปุ่มพิมพ์เรียกฟังก์ชันที่ไม่มีอยู่) |
| `3.2.4` | `(หน้าจอเดิมมีแต่ไม่ทำงาน)` | `GET /reports/acc-detail` | ★ พัฒนาใหม่ให้ใช้งานได้จริง + แยกยอดรับ/จ่ายตามหมวดที่แบบรายงานกำหนด |
| `3.3.1` | `(ไม่มี)` | `GET https://{{URL}}/health/live` | เพิ่มตาม template api-app / api-internal 0.8.0 · api-app ใช้ APIBaseRepository.ready() ยิงเส้นนี้ตรวจ api-internal |
| `3.4.1` | `(ไม่มี — ระบบเดิมนายทะเบียนใช้ GET /reqshr/list/{rqRcode}?action=1&recordStatus=1 ในเมนู 104 ของหน้าจอศาลเจ้าเอง)` | `GET /approvals` | ★ ออกแบบใหม่ตามสัญญาของระบบพิจารณาคำร้องกลาง · รหัสสำนักทะเบียนดึงจาก token (client ส่งเองไม่ได้) · กรองสถานะ/ประเภท/ช่วงวันที่/คำค้น เรียงลำดับ และแบ่งหน้าที่ server · (v1.3) รับตัวกรอง `officerPid` (→ `ADD_OFFICER` ผู้พิจารณา) และ `employeePid` (→ `ADD_EMP` ผู้บันทึกคำขอ) จาก client แทนผูกกับ JWT — เตรียมมุมมอง "คำร้องที่ค้างอยู่" ของ employee (ใช้ `employeePid` + `status=pending`; `officerPid` มีค่าเมื่อพิจารณาแล้วเท่านั้น) แต่ `requestRcode` ยังบังคับจาก token · ตรวจสิทธิ์ EMP_DB หลักที่ 33 (v1.4: ผู้ไม่มีสิทธิ์ไม่ถูก 403 — เห็นเฉพาะที่ตนบันทึก + ทุกแถวมี `isOwner` ให้ PS-02 โหมดสถานะการอนุมัติ/วันที่ยื่น) · `totalItems` ใช้เป็นตัวเลขรอพิจารณาบนแท็บ |
| `3.4.2` | `(ไม่มี — ระบบเดิมใช้ GET /reqshr/{rqRcode}/{rqId}?action=1 ที่คืนข้อมูลคำขอทั้งก้อนรวมข้อมูลส่วนบุคคล)` | `GET /approvals/{requestRcode}/{requestId}` | ★ คืนเฉพาะข้อมูลที่นายทะเบียนใช้พิจารณา ไม่มีเลขประจำตัวประชาชน/หนังสือเดินทาง · ตรวจสิทธิ์ EMP_DB หลักที่ 33 และสำนักทะเบียนก่อนคืนข้อมูล · 404 เมื่อยังไม่ส่งพิจารณาหรือถูกจำหน่าย |
| `3.4.3` | `(ไม่มี)` | `GET /approvals/count` | ★ ออกแบบใหม่ — นับที่ฐานข้อมูล (`COUNT` เฉพาะ `REC_STATUS = 2`) คืน `{ pending, expire }` (รูปแบบเดียวกับ api-request-family — `expire` คืน 0 เสมอ เพราะยังไม่มีเกณฑ์เกินกำหนด) ไม่ต้องดึงรายการมานับ · เงื่อนไขชุดเดียวกับ `3.4.1` (สำนักทะเบียนจาก token, ไม่ถูกจำหน่าย, สถานะ 2/3/9) · รับตัวกรอง `requestPlace` (optional — รหัสสำนักทะเบียน 4 หลัก ไม่ส่ง = ใช้จาก token · ส่งมาใช้ค่านั้น ไม่ตรวจเทียบกับของผู้ใช้ เหมือน api-request-family)/`officerPid`/`employeePid`/`requestType`/`requestDateFrom`/`requestDateTo` · ตรวจสิทธิ์ EMP_DB หลักที่ 33 |

---

## 5. สรุปสิ่งที่ปรับปรุงจากระบบเดิม

1. **เลิกใช้ `?action=` ทั้งหมด** — ระบบเดิมใช้ `?action=1,2,3,4,90,99` อัดหลายการกระทำบน route เดียว · ระบบใหม่แยกเป็น sub-resource ที่สื่อความหมาย เช่น `/submission`, `/cancellation`, `/status`, `/beginning-balance`, `/registration-number` (ส่วนการบันทึกผลพิจารณาย้ายไปอยู่ใต้ `/approvals` — ดูข้อ 11)
2. **เปลี่ยนชื่อกริยาเป็น resource** — `/insert_purpose`, `/update_rate/{id}`, `/insert_site` → `POST /rental-purposes`, `PUT /rental-rates/{id}`, `POST /rental-sites`
3. **รวมเส้นค้นหาที่ทำงานเหมือนกัน** — ค้นหาศาลเจ้า 3 เส้นเดิม (ตามจังหวัด/อำเภอ, ตามชื่อ, list ทั้งหมด) → `2.2.1` เส้นเดียว + เพิ่ม paginate (page/pageSize)
4. **nested resource ตามความเป็นเจ้าของ** — `/officer/{shrineId}` → `/shrines/{shrineId}/officers` (ส่วน `/shrimg` ย้ายไป api-image `/image/v1/shrine` แล้ว — ไม่อยู่ใน api-shrine)
5. **ลดจำนวน round-trip** — `3.1.1` รวม 5 call ของหน้าค้นหาเป็น 1 call · `3.1.3` รวม purpose+rate+site+age เป็น 1 call (เดิม 3-4 ครั้ง)
6. **บังคับกฎธุรกิจการเช่า** — `3.1.2` ตรวจความพร้อมให้เช่า + `2.6.3` ตอบ 409 เมื่อทรัพย์สินยังไม่กำหนด purpose+rate+site (ระบบเดิมไม่ตรวจ)
7. **เพิ่มการตรวจสอบที่ระบบเดิมไม่มี** — เลขทะเบียนศาลเจ้าซ้ำ → 409 · รายการรางวัลซ้ำ → 409 · ราคาเริ่มต้นต้องไม่เกินราคาสูงสุด → 400
8. **แก้ชื่อ parameter ที่พิมพ์ผิดในระบบเดิม** — `groudType` → `groupType` (คงชื่อคอลัมน์ `GROUD_TYPE` ในฐานข้อมูลไว้)
9. **ทำรายงานที่ระบบเดิมไม่เคยทำงานให้ใช้ได้จริง** — `3.2.3` รายการส่งเก็บกรม และ `3.2.4` บัญชีรายรับ-รายจ่าย (หน้าจอเดิมมีแต่ไม่มีการเรียก API)
10. **ไม่รับข้อมูลผู้ทำรายการจาก client** — เดิมส่ง `employeePid` / `addEmp` มากับ body · ระบบใหม่เติมจาก JWT ที่ฝั่ง server
11. **ย้ายการพิจารณาคำขอไประบบพิจารณาคำร้องกลาง** — นายทะเบียนอนุมัติ/ไม่อนุมัติคำขอศาลเจ้าที่ web-approval-officer
    ร่วมกับทะเบียนอื่น (`3.4.1`, `3.4.2`, `3.4.3`, `2.1.6`) · ตรวจสิทธิ์ EMP_DB หลักที่ 33 และสำนักทะเบียนที่ server ·
    กันการพิจารณาซ้ำด้วย row lock + `409 ALREADY_DECIDED` (ระบบเดิมไม่กัน) · `2.1.6` รับหลายคำขอในครั้งเดียว (array)

---

## 6. การเชื่อมต่อระบบพิจารณาคำร้องกลาง (web-approval-officer)

ระบบพิจารณาคำร้องกลาง (`web-approval-officer`, base `/approval-officer/app/`) รวมการอนุมัติคำร้องของทุกทะเบียนไว้ที่เดียว ·
ทะเบียนศาลเจ้าเป็นแท็บ **"ทะเบียนศาลเจ้า"** (`app/registries/shrine/`) เรียก API ของ api-shrine ผ่าน gateway โดเมนเดียวกัน
(cookie `token` เดียวกับหน้าจอศาลเจ้า) · หน้าจอนี้ **ไม่นับเป็นหน้าจอ PS** (ยังคง 42 หน้าจอ) — รายละเอียดฝั่งหน้าจอดู
`Program-Spec_SHRINE_v1.docx` ภาคผนวก ก และลำดับงานดู `WORKFLOW.md` Flow 1 ข้อ 1.3

**สิทธิ์และขอบเขตข้อมูล**

| เรื่อง | กติกา | ตรวจที่ |
|---|---|---|
| เห็นแท็บ / เรียก `3.4.2`, `3.4.3` | EMP_DB หลักที่ 33 (นับจาก 1) = `1` อนุมัติได้ หรือ `2` ดูอย่างเดียว · ค่าอื่น/สั้นกว่า 33 หลัก = ไม่มีสิทธิ์ → `403` | portal (ซ่อนแท็บ) + api-app `ApprovalController` |
| เรียก `3.4.1` | สิทธิ์ `1`/`2` = เห็นคำขอทั้งสำนักทะเบียน · **ไม่มีสิทธิ์ (เจ้าหน้าที่ผู้บันทึกคำขอที่ใช้ PS-02) = ไม่ 403 แต่เห็นเฉพาะคำขอที่ตนบันทึก** — server บังคับ `employeePid` = `personalID` ใน token (ค่าที่ client ส่งถูกเพิกเฉย) · ไม่มีรหัสสำนักทะเบียนใน token → `403` | api-app `ApprovalController.findAll` |
| `isOwner` (แถวของ `3.4.1`) | `true` เมื่อผู้บันทึกคำขอ (`ADD_EMP`) = `personalID` ใน token — PS-02 ใช้เปิด/ปิดปุ่ม "ดูรายละเอียด" · **ไม่คืนเลขประจำตัวประชาชนของผู้บันทึก** (internal ส่ง `employeePid` ให้ gateway คำนวณแล้วตัดทิ้ง) · เป็นการควบคุมที่หน้าจอ — `2.1.2` ยังไม่ตรวจเจ้าของที่ server | api-app `RequestService.findApprovals` |
| บันทึกผล `2.1.6` | EMP_DB หลักที่ 33 = `1` เท่านั้น → ไม่เช่นนั้น `403` (ทั้งชุด) | portal (ซ่อนปุ่ม) + api-app |
| สำนักทะเบียน | เห็น/บันทึกได้เฉพาะคำขอที่ `RQ_RCODE` = สำนักทะเบียนของผู้ใช้ (จาก token) · `3.4.1`/`3.4.3` ไม่รับ rcode จาก client · `3.4.2` path rcode ไม่ตรง → `403` · `2.1.6` มีรายการใดที่ rcode ไม่ตรง → `403` ทั้งชุด | api-app |
| ตัวกรองผู้ปฏิบัติงาน | `officerPid` (ผู้พิจารณา `ADD_OFFICER`) / `employeePid` (ผู้บันทึกคำขอ `ADD_EMP`) ส่งจาก client ใน `3.4.1`/`3.4.3` — **ไม่ใช้ `personalID` จาก token** (เตรียมไว้ใช้ดูคำร้องค้างของ employee) แต่ขอบเขตสำนักทะเบียนยังบังคับจาก token · ข้อยกเว้น: `3.4.1` ของผู้ไม่มีสิทธิ์หลักที่ 33 บังคับ `employeePid` = ตนเอง | api-app |
| สถานะที่แสดง | เฉพาะคำขอที่ส่งพิจารณาแล้ว `REC_STATUS` 2/3/9 และ `CANCEL_CODE = 0` (สถานะ 1 = ยังไม่ส่ง ไม่แสดง) | api-internal |

**การแปลงค่าระหว่าง portal กับ API**

| portal (`ApprovalRecord` / `ListParams`) | API ศาลเจ้า |
|---|---|
| `status`: `pending` / `approved` / `rejected` | `REC_STATUS` 2 / 3 / 9 (query `status` ส่งค่าเดียวกัน) |
| `program` | `requestType` (1–6) |
| `dateFrom` / `dateTo` (ISO) | `requestDateFrom` / `requestDateTo` (Number(8) พ.ศ.) |
| `keyword` | `keyword` (เลขที่ใบคำร้อง / ชื่อผู้ยื่น / ชื่อศาลเจ้า) |
| `sortBy`: `requestNo` / `submittedDate` / `officerName` / `applicantName` / `status` | `sortBy`: `requestId` / `requestDate` / `employeeName` / `requestorName` / `recordStatus` |
| `page` / `size` | `page` / `pageSize` (≤ 100) · `total` = `pagination.totalItems` |
| ตัวเลขบนแท็บ (จำนวนที่ค้างพิจารณา) | `3.4.3` `GET /approvals/count` → `{ pending, expire }` (แทนการเรียก `3.4.1` ด้วย `pageSize=1`) |
| `id` | `"{requestRcode}-{requestId}"` เช่น `7704-1200001` |
| `officerName` (ผู้ปฏิบัติงาน) | `employeeName` (`EMP_NAME`) |
| `decidedDate` | `dateStatus` เมื่อสถานะเป็น 3/9 |
| decide `approve` / `reject` + `remark` (เลือกหลายรายการได้) | `2.1.6` `PATCH /approvals` body **array** `[{ "requestRcode", "requestId", "decision": "approved" \| "rejected", "remark" }, …]` ≤ 20 รายการ · อ่านผลจาก `results[]` |

**ผลลัพธ์ของการบันทึกผล (`2.1.6`) → `errorCode` ของ portal**

ตอบ `200 { total, succeeded, failed, results[] }` เมื่อ body ถูกต้องและมีสิทธิ์ — portal อ่านผล**รายรายการ**จาก `results[]`
(แต่ละรายการ commit แยกกัน รายการที่พิจารณาไม่ได้ไม่ทำให้รายการอื่นล้ม):

| ผลรายรายการใน `results[]` | portal แสดงเป็น |
|---|---|
| `success: true` — `{ requestRcode, requestId, recordStatus, shrineId? }` | สำเร็จ |
| `success: false`, `status: 409`, `errorCode: "ALREADY_DECIDED"` — สถานะไม่ใช่ 2 / ถูกจำหน่าย / มีผู้อื่นกำลังบันทึก | `ALREADY_DECIDED` |
| `success: false`, `status: 404` | `NOT_FOUND` |
| `success: false`, `status: 409` (ไม่มี `errorCode` เช่น เลขทะเบียนศาลเจ้าเต็ม) / `status: 500` | ไม่สำเร็จ (กรุณาลองใหม่) |

ความผิดพลาดที่ทำให้**ทั้งชุด**ไม่ถูกประมวลผล (ตอบ HTTP error ปกติ ไม่มี `results[]`):

| HTTP | body | portal แสดงเป็น |
|---|---|---|
| 400 | `{ errorMessage, failedField: "remark", errorCode: "REMARK_REQUIRED" }` — มีรายการ `rejected` ที่ไม่ระบุเหตุผล | `REMARK_REQUIRED` |
| 400 | `{ errorMessage }` — body ไม่ใช่ array / ว่าง / เกิน 20 / มีคำขอซ้ำ / key ผิดรูปแบบ | ข้อมูลไม่ถูกต้อง |
| 403 | `{ errorMessage }` — ไม่มีสิทธิ์อนุมัติ หรือมีรายการที่ไม่ใช่สำนักทะเบียนของผู้ใช้ | `NO_PERMISSION` |

**config ของแท็บ (`app/registries/shrine/config.ts`)** — `code: "shrine"`, `name: "ทะเบียนศาลเจ้า"`, `empDbPosition: [33]`,
`allowBulk` เปิดได้แล้ว (`2.1.6` รับ array ≤ 20 รายการ ทำทีละรายการตามลำดับและ commit แยก — การอนุมัติคำขอตั้งศาลเจ้าที่ต้องออกเลขทะเบียนและย้ายข้อมูลจึงไม่กระทบรายการอื่น),
`remark: { approve: "none", reject: "required", maxLength: 1000 }`, ตัวกรองโปรแกรม = ประเภทคำขอ 1–6

---

## 7. เอกสารอ้างอิง

| ไฟล์ | เนื้อหา |
|---|---|
| `API-Spec_SHRINE_v1.xlsx` | เอกสาร API ฉบับเต็ม — Request / Response / ตัวอย่าง / FIELD DB / mapping เก่า-ใหม่ |
| `openapi.yaml` | OpenAPI 3.1 สร้างจากแหล่งเดียวกัน · import เข้า Swagger UI หรือ Postman ได้ |
| `Program-Spec_SHRINE_v1.docx` | รายละเอียด 42 หน้าจอ พร้อมการเชื่อมโยงกับ API แต่ละเส้น |
| `WORKFLOW.md` | ลำดับการทำงานของระบบ และลำดับการเรียก API ต่อ flow |
| `../02-plan/TASK-BACKLOG_SHRINE_v1.xlsx` | ลำดับการพัฒนา API และหน้าจอ |
| `../03-analysis/comparison.html` | เปรียบเทียบระบบเดิมกับระบบใหม่แบบเห็นภาพ |
