# ตรวจสอบ API โมดูลการเช่า — MOI3 (เช่า 3) ↔ MOI4 (เช่า 4) ↔ โค้ดจริง

> อัปเดตล่าสุด: 2026-09-22
> เอกสารนี้ต่อยอดจาก `api-comparison.html` (เทียบ "เอกสาร MOI3" กับ "สเปกที่ออกแบบ") โดยเพิ่มชั้นที่ยังไม่มีที่ไหน
> คือ **ตรวจสเปกกับโค้ดจริงใน `SourceCode_MOI4/api-shrine-app` และ `api-shrine-internal`** ว่า implement ตรงหรือไม่
> แหล่งอ้างอิงสเปก: `docs/01-spec/API-Spec_SHRINE_v1.xlsx` sheet `Mapping_Old_New` (แถว 2.6.x, 2.7.x, 3.1.2, 3.1.3)

---

## สรุปภาพรวม

โมดูลการเช่าแบ่งเป็น 3 กลุ่ม: **2.6 การเช่า** (ตัวสัญญา), **2.7 ตารางรหัสการเช่า** (master data: purpose/rate/site/age),
และ **3.1.2 / 3.1.3** (ฟีเจอร์ใหม่ที่ระบบเดิมไม่มี) — ตรวจโค้ดจริงแล้วพบว่า **implement ครบทุกเส้นทั้ง 2 repo**
(router → controller → service → repository ทุกชั้น + มี test คู่กันหมด) ตรงกับที่ backlog `BE-08`/`BE-09` ระบุว่า Done

---

## 2.6 การเช่า (ตัวสัญญาเช่า)

| API | ชื่อ | MOI3 (เดิม) | MOI4 (สเปกใหม่) | โค้ดจริง (ยืนยันแล้ว) | สิ่งที่เปลี่ยน |
|---|---|---|---|---|---|
| 2.6.1 | ค้นหารายการเช่าของทรัพย์สิน | `GET /rental/{assetId}` | `GET /assets/{assetId}/rentals` | ✅ `rental-router.ts:34` → `rentalController.findByAsset` | resource-oriented |
| 2.6.2 | ค้นหารายการเช่าทั้งหมดของศาลเจ้า | `GET /rental/{shrineId}?action=2` | `GET /shrines/{shrineId}/rentals` | ✅ `shrine-rental-router.ts:30` → `rentalController.findByShrine` (คนละ router แต่ใช้ controller/service ร่วมกับ 2.6.1) | แยก path ชัดเจน ไม่ทับ `?action=` กับ 2.6.1 |
| 2.6.3 | เพิ่มข้อมูลการเช่า | `POST /rental/{assetId}` | `POST /assets/{assetId}/rentals` | ✅ `rental-router.ts:35` — validate ผ่าน `rentalValidator.validateRentalCreate` | ★ เพิ่มตรวจกฎธุรกิจ: asset ต้องมี purpose+rate+site ครบ ไม่งั้น 409 |
| 2.6.4 | ปรับปรุงข้อมูลการเช่า | `PUT /rental/{assetId}/{rentalId}?action=1` | `PUT /assets/{assetId}/rentals/{rentalId}` | ✅ `rental-router.ts:36` | ตัด `?action=1` |
| 2.6.5 | จำหน่ายข้อมูลการเช่า | `PUT /rental/{assetId}/{rentalId}?action=2` | `PATCH .../rentals/{rentalId}/cancellation` | ✅ `rental-router.ts:37` → `rentalController.cancel` | แยก sub-resource `/cancellation` แทน `?action=2` |

Mount จริงใน `api-shrine-app/src/index.ts`:
```
.use("/shrines/:shrineId/rentals", shrineRentalRouter...)   // 2.6.2
.use("/assets/:assetId/rentals", rentalRouter...)            // 2.6.1, 2.6.3, 2.6.4, 2.6.5
```

---

## 2.7 ตารางรหัสการเช่า (master data)

| API | ชื่อ | MOI3 (เดิม) | MOI4 (สเปกใหม่) | โค้ดจริง | สิ่งที่เปลี่ยน |
|---|---|---|---|---|---|
| 2.7.1 | ค้นหาวัตถุประสงค์ | `GET /purpose?groudType=` | `GET /rental-purposes` | ✅ `rental-purpose-router.ts:29` | แก้คำผิด `groudType` → `groupType` |
| 2.7.2 | เพิ่มวัตถุประสงค์ | `POST /insert_purpose` | `POST /rental-purposes` | ✅ `rental-purpose-router.ts:30` | verb → resource |
| 2.7.3 | แก้วัตถุประสงค์ | `PUT /update_purpose/{id}` | `PUT /rental-purposes/{purposeId}` | ✅ `rental-purpose-router.ts:31` | verb → resource |
| 2.7.4 | ค้นหาอัตราค่าเช่า | `GET /rate?purposeId=` | `GET /rental-rates` | ✅ `rental-rate-router.ts:29` | — |
| 2.7.5 | เพิ่มอัตรา | `POST /insert_rate` | `POST /rental-rates` | ✅ `rental-rate-router.ts:30` | + validate `startRate <= endRate` |
| 2.7.6 | แก้อัตรา | `PUT /update_rate/{id}` | `PUT /rental-rates/{rateId}` | ✅ `rental-rate-router.ts:31` | — |
| 2.7.7 | ค้นหาทำเล | `GET /site?rateId=` | `GET /rental-sites` | ✅ `rental-site-router.ts:29` | — |
| 2.7.8 | เพิ่มทำเล | `POST /insert_site` | `POST /rental-sites` | ✅ `rental-site-router.ts:30` | — |
| 2.7.9 | แก้ทำเล | `PUT /update_site/{id}` | `PUT /rental-sites/{siteId}` | ✅ `rental-site-router.ts:31` | — |
| 2.7.10 | ค้นหาอายุสัญญา | `GET /rental-age` | `GET /rental-ages` | ✅ `rental-age-router.ts:25` | เอกพจน์ → พหูพจน์ |

Mount จริง:
```
.use("/rental-purposes", rentalPurposeRouter...)
.use("/rental-rates", rentalRateRouter...)
.use("/rental-sites", rentalSiteRouter...)
.use("/rental-ages", rentalAgeRouter...)
```

---

## ฟีเจอร์ใหม่ที่ MOI3 ไม่มีเลย

| API | ชื่อ | MOI3 | MOI4 | โค้ดจริง | เหตุผล |
|---|---|---|---|---|---|
| 3.1.2 | ตรวจความพร้อมให้เช่า | — ไม่มี | `GET /assets/{assetId}/rental-eligibility` | ✅ `rental-eligibility-router.ts:30` mount ที่ `/assets/:assetId/rental-eligibility` | คุมกฎ purpose+rate+site ครบก่อนเช่าได้ — เปิด/ปิดปุ่ม "บันทึก" |
| 3.1.3 | ดึงรหัสเช่าแบบ cascade | เดิมยิง 4 เส้นแยก (`/purpose`→`/rate`→`/site`→`/rental-age`) | `GET /rental-config` | ✅ `rental-config-router.ts:30` mount ที่ `/rental-config` | รวม purpose+rate+site+age เป็น 1 call ลด round-trip ตอนโหลด dropdown สัญญาเช่า |

---

## กฎธุรกิจสำคัญที่เชื่อมทุกเส้นเข้าด้วยกัน

`Asset` จะเปิดให้เช่าได้ (2.6.3 บันทึกสำเร็จ) ก็ต่อเมื่อมี **purposeId + rate + siteId ครบ** จาก 2.7.x แล้วเท่านั้น
— ระบบเดิม (เช่า 3) **ไม่ตรวจกฎนี้ที่ backend เลย** ทำให้มีสัญญาเช่าที่ข้อมูลไม่ครบหลุดเข้า DB ได้จริง
ระบบใหม่ (เช่า 4) เพิ่ม **3.1.2** มาบังคับ และยืนยันจากโค้ดแล้วว่า validate ถูกเสียบไว้ที่ `rentalValidator.validateRentalCreate`
ในเส้น 2.6.3 จริง (ตอบ `409` ถ้าไม่ครบ ตามมาตรฐาน error ใน `CLAUDE.md` §4.3)

---

## สถานะ implementation (ตรวจกับโค้ด ไม่ใช่แค่สเปก)

| Layer | api-shrine-app | api-shrine-internal |
|---|---|---|
| router | ✅ ครบ 8 router (rental, shrine-rental, rental-purpose, rental-rate, rental-site, rental-age, rental-eligibility, rental-config) | ✅ ครบเหมือนกัน |
| controller / service / repository | ✅ ครบทุกตัว | ✅ ครบทุกตัว |
| schema / validate (Zod) | ✅ ครบ | ✅ ครบ |
| test | ✅ มีคู่กันทุกไฟล์ (router/controller/service/repository/validate) | ✅ มีคู่กันทุกไฟล์ |

**สรุป:** โมดูลการเช่าทั้งหมด (`BE-08`, `BE-09` ใน `TASK-BACKLOG_SHRINE_v1.xlsx`) implement เสร็จสมบูรณ์ ไม่มีเส้นไหนตกหล่นหรือ path ไม่ตรงสเปก
