# API Build Handoff — ระบบทะเบียนศาลเจ้า (ส่งต่อให้ Claude Code)

> เอกสารนี้สรุปงานออกแบบทั้งหมดที่ทำเสร็จแล้ว (ฝั่ง SA) และวางแผนขั้นตอนสำหรับให้ **Claude Code**
> เขียนโค้ด backend (`api-shrine` — app + internal) ต่อ ไม่ต้องอ่าน `CLAUDE.md` ทั้งไฟล์ก่อนก็เริ่มงานได้ —
> เอกสารนี้สรุปส่วนที่เกี่ยวกับ backend ให้ครบแล้ว
> ผู้จัดทำ: ทีม SA (Pleum) · อัปเดต: 2026-09-08

> **อัปเดต 2026-11-27 — `BE-16` ระบบพิจารณาคำร้องกลาง (เสร็จแล้ว ยังไม่ commit):** นายทะเบียนอนุมัติ/ไม่อนุมัติคำขอศาลเจ้าที่
> **web-approval-officer** (แท็บ "ทะเบียนศาลเจ้า", EMP_DB หลักที่ 33) แทนหน้าจอ PS-14 — ทั้ง 2 repo เพิ่มโมดูล `approval`
> (router mount `/approvals`, controller เรียก `RequestService` เดิมเพื่อให้ lock/บันทึกผล/ออกเลขอยู่ในทรานแซกชันเดียว):
> `3.4.1` `GET /approvals` (rcode จาก token, กรอง REC_STATUS 2/3/9 + CANCEL_CODE 0, filter/sort/paging ที่ server) ·
> `3.4.2` `GET /approvals/{rcode}/{id}` (ไม่มี PID) · `2.1.6` ย้ายจาก `/requests/{rcode}/{id}/result` เป็น
> `PATCH /approvals/{rcode}/{id}` — `SELECT … FOR UPDATE WAIT 3` แล้วตรวจ `REC_STATUS = 2` และ `CANCEL_CODE = 0` ไม่ผ่าน →
> `409 { errorCode: "ALREADY_DECIDED" }`, ไม่อนุญาตไม่มีเหตุผล → `400 { failedField: "remark", errorCode: "REMARK_REQUIRED" }`,
> ชื่อ/ตำแหน่งนายทะเบียนเติมจาก loginInfo (`util/login-info-util.ts`, ตำแหน่ง port จาก `getOfficerPosition` ของ MOI3),
> ไม่เขียน `APPROVE_NO`/`APPROVE_DATE` แล้ว · ต้องยืนยันกับ DBA: `FOR UPDATE` บน view `V4_REQSHR` และ `NLS_LENGTH_SEMANTICS`
> (ดู CLAUDE.md §8 ข้อ 16–19) · **บั๊กเดิมที่พบระหว่างทำ (ยังไม่แก้):** `api-shrine-app` `RequestService.updateItem` (2.1.4)
> ส่งต่อแค่ `toFields(item)` ทำให้ข้อมูลลูก (`newShrineReg`/`reqOfficers`/`newAsset`/`reqRental`/`withdrawRequest`) หายเมื่อเรียกผ่าน gateway
>
> **สถานะปัจจุบัน (2026-09-11):** repo backend ทั้ง 2 ตัว **สร้างจริงแล้ว** ไม่ใช่แค่ template อีกต่อไป —
> อยู่ที่ `SourceCode_MOI4/api-shrine-app` และ `SourceCode_MOI4/api-shrine-internal` (sibling ของ
> `SourceCode_MOI3/`) บน branch `feature/moi4` ทั้งคู่ · package name ทั้งสอง repo คือ `api-shrine`
> เหมือนกัน แยกกันด้วย git path เท่านั้น (`application/backend` = gateway, `internal/backend` =
> business logic) · **`INF-01`, `BE-02`, `BE-03`, `BE-04`★, `BE-05`, `BE-06`★, `BE-07`★, `BE-08`★, `BE-09`, `BE-11`,
> `BE-12`, `BE-13`, `BE-15` เสร็จแล้ว, `BE-14` เสร็จบางส่วน** (2.7.1–2.7.10 ตารางรหัสการเช่า · 2.2.1–2.2.9 ทะเบียนศาลเจ้า + บันทึกทีเดียว all-or-nothing ·
> 2.3.1–2.3.3 ผู้จัดการปกครอง · 2.4.1–2.4.4 ทรัพย์สิน · 2.6.1–2.6.5 การเช่า · 3.1.2 ตรวจสอบความพร้อมให้เช่า ·
> 2.5.1 อ่านรูป (read-through ไป api-image-internal — **คืนกลับมาและเสร็จ 2026-12-02** ใน `api-shrine-app` เท่านั้น ไม่มีโค้ดใน api-shrine-internal; env `INTERNAL_API_IMAGE_URL` / `INTERNAL_API_IMAGE_TIMEOUT`) · ~~2.5.2–2.5.4 เพิ่ม/แก้/ลบรูป~~ (**ยกเลิก 2026-11-06** — ถอดโค้ดออกจากทั้ง 2 repo แล้ว ย้ายไปใช้
> ระบบจัดเก็บเอกสารกลาง api-image `/image/v1/shrine` ที่ web เรียกผ่าน `@cdtlib/vuetify-scanner` · เลิกใช้
> `SHRINE_IMAGE_BASE_PATH` และ `APP_JSON_BODY_LIMIT` แล้ว — ลบออกจาก ConfigMap
> `deployment/k8s/Internal/Env/shrine-config.yaml` ได้ · 2.4.2 ไม่พ่วง `images[]` แล้ว คงแค่ `imageCount`) · 2.8.1–2.8.3 บัญชีรายรับ-รายจ่าย
> (`TAB_ACC_DETAIL`/`SHRINEDB.VACC_DETAIL` — กฎธุรกิจข้อ 8 เฉพาะสำนักทะเบียนส่วนกลาง 1099 บังคับที่
> `api-shrine-app` controller ด้วย `assertCenterPermission`, ตอบ `403` ทุก endpoint ถ้า rcode ไม่ใช่ `1099`) ·
> 2.1.1–2.1.4 คำขอ (เฉพาะบันทึก/ค้นหา) — insert REQSHR +
> ข้อมูลลูก (`newShrineReg`/`reqOfficers[]`/`newAsset[]`/`reqRental[]`/`withdrawRequest`) ในทรานแซกชันเดียว
> แล้วเรียกยืนยันเลขที่คำขอผ่านระบบร่วม gendocctl (`1.1.7`, `docReg=5/docType=1/docTypeSub=0` ยืนยันจากโค้ด
> เดิม MOI3 `ShrineRegService.java`) — `reqOfficers[]` insert ลง `TAB_SHRINE_OFFICER` เดียวกับที่ `BE-06` ใช้
> (คอลัมน์ `RQ_RCODE/RQ_ID/RQ_ORDER`, `SHRINE_ID`/`OFFICER_ID` ปล่อย 0 ไปก่อน คำนวณจริงตอนอนุมัติที่ `BE-13`
> ยืนยันจาก `OfficerRepository.insertShrineOfficerByRequest` ของ MOI3) · **ยังไม่มีตัวอย่างโค้ดเดิมยืนยันชื่อ
> view `VREQSHR`/`VREQ_NEW`/`VREQ_ASSET`/`VREQ_WITHDRAW`/`VREQ_RENTDETAIL`/`VSHRINE_OFFICER` ตรง ๆ เพราะ
> `API-GEN-SHRINE` (MOI3) ไม่มีโมดูลคำขอเลย — สรุปชื่อ view ตามรูปแบบเดียวกับตารางอื่นทั้งหมด (`TAB_X` → `VX`)
> ต้องยืนยันกับ DBA ก่อนขึ้น production** · 2.1.5–2.1.7 คำขอ ส่วน workflow การพิจารณา (`BE-13`, เสร็จแล้ว) —
> `2.1.5` เปลี่ยน `REC_STATUS` 1→2 (ส่งพิจารณา) · `2.1.6` บันทึกผลพิจารณา (`decision=approved/rejected` →
> `REC_STATUS=3/9`) — **เมื่อ `approved` และ `requestType=1` (ขอตั้งศาลเจ้าใหม่) เท่านั้น** ออกเลขทะเบียนศาลเจ้า
> จริง (สูตรเดียวกับ `2.2.3`: `requestRcode`(4 หลัก)+running 3 หลัก, running เต็มตอบ `409`), สร้าง `TAB_SHRINE`
> จาก `newShrineReg` ที่บันทึกไว้ตอน `2.1.1`, ย้ายผู้จัดการปกครองที่รอไว้ (`TAB_SHRINE_OFFICER` แถว pending →
> คำนวณ `OFFICER_ID = RQ_ORDER + MAX(OFFICER_ID)` จริงของศาลเจ้านั้น) และย้ายทรัพย์สินที่รอไว้
> (`TAB_REQ_ASSET` → `TAB_ASSET`) ทั้งหมดในทรานแซกชันเดียว — ขอบเขต "เฉพาะ requestType=1" ยืนยันจาก
> `TASK-BACKLOG_SHRINE_v1.xlsx` และ `WORKFLOW.md` Flow 1 (request ประเภทอื่นไม่มีการย้ายข้อมูลอัตโนมัติที่
> เอกสารระบุไว้) · `2.1.7` จำหน่าย/ยกเลิกคำขอ — `source=office/center`, `source=center` ต้องมีสิทธิ์ส่วนกลาง
> (`rcode=1099`) ตรวจที่ `api-shrine-app` controller ด้วย `assertCancellationPermission` (รูปแบบเดียวกับ
> `shrine-controller.ts`) ไม่ใช่ business logic ฝั่ง internal · `3.1.3` ดึงตารางรหัสการเช่าแบบลำดับชั้น
> (Cascade, `BE-03`, เสร็จแล้ว) — รวม purpose→rate→site (ตามลำดับชั้น FK จริง) + rentalAges[] เป็น 1 call
> ไม่มี repository ของตัวเอง ประกอบจาก repository ของ 2.7.1-2.7.10 โดยตรง · `3.1.1` ดึงข้อมูลศาลเจ้าแบบรวม
> (Shrine Summary, `BE-05`, เสร็จแล้ว) — รวม 5 API call ของหน้าค้นหา/แก้ไขเป็น 1 call เลือกเฉพาะส่วนที่
> ต้องการด้วย query `include` (ไม่มี repository ของตัวเอง ประกอบจาก 2.2/2.3/2.4/2.6/2.8) — include ไม่มีค่า
> `images` (รูปภาพอยู่ที่ api-image) · `2.9.1-2.9.2` ศาลเจ้า
> ดีเด่น (`BE-15`, เสร็จแล้ว) — บันทึกหลายรายการในทรานแซกชันเดียว ซ้ำ (SHRINE_ID+ANNOUNCE_YEAR) → `409` ·
> `3.2.1-3.2.2` รายงานสารบัญศาลเจ้า/ทะเบียนทรัพย์สิน (`BE-14`, **เสร็จบางส่วน**) — ไม่มี repository ของตัวเอง
> ประกอบจาก ShrineRepository/AssetRepository · **`3.2.3`/`3.2.4` (รายงานส่งเก็บกรม/บัญชีรายรับ-รายจ่าย)
> ยังไม่ implement** — ต้องการฟิลด์แยกหมวดรายรับ-รายจ่าย (เช่น landRentIncome, serviceFee10) ที่
> `TAB_ACC_DETAIL` ไม่มีคอลัมน์รองรับ (มีแค่ `RECEIVE_AMOUNT`/`PAYMENT_AMOUNT` รวม) — ตรวจโค้ดเดิม MOI3
> (`Acc.vue`/`AccDetail.vue`) แล้วยืนยันว่าเป็นหน้าจอที่ไม่เคยทำงานจริงตลอดอายุระบบเดิม (`getListsShrine()`
> return ก่อนเรียก API, ไม่มี logic คำนวณหมวดให้อ้างอิงเลย) — **ต้องขอแบบรายงานจริงจากผู้ใช้ก่อนพัฒนา** (ตาม
> ประเด็นค้าง #2 ด้านล่าง) · **`format=pdf` (ทั้ง 4 เส้นของ `3.2`) ก็ยังไม่ implement เช่นกัน** — ยังไม่มี PDF
> library ในโปรเจกต์ (schema รับแค่ `format=json`)
> — ครบทั้ง 2 repo, unit test ผ่านครบ 100% ของไฟล์ใหม่แต่ละ task (coverage โมดูลใหม่ 100%), commit แล้วบน
> branch `feature/moi4` ยังไม่ push) — งานที่ต่อจากนี้: ตัดสินใจกับลูกค้าเรื่อง `3.2.3`/`3.2.4` แล้วค่อยเก็บ
> ตกให้ครบ จากนั้นไปต่อที่ `QA-02`/`QA-03` (ดูตาราง §4)
> ทำงานใน `SourceCode_MOI4/` โดยตรง ไม่ต้อง clone จาก `TEMPLATE/` ซ้ำอีก (ใช้ `TEMPLATE/` เป็นข้อมูลอ้างอิง
> pattern เท่านั้น)
>
> **ingress ที่ใช้ deploy จริง:** `https://e-service4.bora.dopa.go.th/api/civil-relational/shrine/v1`
> (เปลี่ยนจากค่าเดิมในสเปกตั้งต้น `/api/gen/shrine/v2` @ `iservices-ng.bora.dopa.go.th` — sync แล้วใน
> `API-Spec_SHRINE_v1.xlsx`, `API-SPEC.md`, `openapi.yaml`; โค้ดไม่กระทบเพราะ router ไม่เคย hardcode prefix)

---

## 0. ไฟล์ที่ต้องแนบมาพร้อมกับเอกสารนี้ (สำคัญ)

เอกสารนี้อ้างอิงไฟล์เหล่านี้ตลอด — ก่อนเริ่มงานกับ Claude Code ให้แนบ/copy มาไว้ในที่เดียวกัน:

| ไฟล์ / โฟลเดอร์ | ใช้ทำอะไร |
|---|---|
| `SourceCode_MOI4/api-shrine-app/` | **repo จริงของ gateway** (`0.8.0-template`, branch `feature/moi4`) — ทำงานที่นี่ |
| `SourceCode_MOI4/api-shrine-internal/` | **repo จริงของ business-logic** (`0.8.0-template`, branch `feature/moi4`) — ต่อ Oracle |
| `api-request-family-app/` | **ตัวอย่าง api-app ที่ implement เสร็จจริงแล้ว** (โมดูลคำขอ) — ต้นแบบหลักของทุก layer (router/controller/service/repository/schema/type) ให้อ้างอิงก่อน `TEMPLATE/example-*` · ⚠️ ต้อง checkout branch `sit` เสมอ |
| `api-request-family-internal/` | คู่กันฝั่ง internal — **implement จริงแล้ว** (ไม่ใช่ barrel เปล่า) มี pattern สำคัญ: Oracle join ข้าม schema (`TABDB.*`), เรียก docctl (axios) ตอนยืนยันบันทึกคำขอ, schema-qualify ตาราง (`WFAMLY.*`) · ⚠️ ต้อง checkout branch `sit` เสมอ |
| `web-request-family/` | **ตัวอย่าง web (Nuxt) ที่ implement เสร็จจริงแล้ว** (โมดูลคำขอ) — ★ ต้นแบบสำคัญที่สุดสำหรับทำความเข้าใจว่ากลุ่ม `1.1` ระบบร่วม (tabdb/docctl/ORS/marry/SSO) **web เรียกตรงเอง** ผ่าน relative path (ไม่ผ่าน backend โปรเจกต์) เพราะ web+API ทั้งหมดอยู่หลัง gateway โดเมนเดียวกัน (`e-service4.bora.dopa.go.th`) — ดู `app/api/tabdb.ts`, `app/api/docctl.ts`, `app/components/RegisterForm.vue` (`acquireDocId()`) |
| `TEMPLATE/api-app/` | ต้นแบบ gateway repo (`0.8.0-template`) — ใช้ดู pattern เท่านั้น (ไม่ใช่ repo ที่ทำงานจริง) |
| `TEMPLATE/api-internal/` | ต้นแบบ business-logic repo (`0.8.0-template`) — ใช้ดู pattern เท่านั้น |
| `docs/01-spec/API-Spec_SHRINE_v1.xlsx` | สเปก API ทั้ง 62 เส้น (แหล่งความจริง) |
| `docs/01-spec/API-SPEC.md` | สรุป API อ่านเร็ว (sync กับ xlsx) |
| `docs/01-spec/openapi.yaml` | OpenAPI 3.1 — import Postman/Swagger ได้ |
| `docs/01-spec/WORKFLOW.md` | ลำดับการทำงาน + กฎธุรกิจ 11 ข้อ + business flow diagram |
| `docs/02-plan/TASK-BACKLOG_SHRINE_v1.xlsx` | task ทั้งหมด (import เข้า tracker ได้) |
| `docs/02-plan/TASK-PLAN.md` | แผน sprint แบบเต็ม (เอกสารนี้สรุปเฉพาะส่วน backend มาให้แล้ว) |
| `Database/shrinedb.xlsx` | LAYOUT DATABASE จริง 18 ตาราง 396 คอลัมน์ — ใช้ตรวจชื่อ/ชนิดฟิลด์เวลาผิดสงสัย |
| `skills/scaffold-shrine-api-module/` | skill scaffold โมดูลใหม่อัตโนมัติตาม convention 0.8.0 |
| ไฟล์นี้ (`API-BUILD-HANDOFF.md`) | บทสรุป + แผนงาน — ให้ Claude Code อ่านเป็นอันดับแรก |

---

## 1. สรุปงานที่ทำเสร็จแล้ว (Recap)

ระบบทะเบียนศาลเจ้า (BORA) กำลัง refactor จากของเดิมอายุ 6 ปี (MOI3 / Project-3) เป็นระบบใหม่
(Project-4) งานออกแบบฝั่ง SA เสร็จสมบูรณ์แล้ว:

- **42 หน้าจอ** (PS-01…PS-42) ออกแบบครบ ไม่ลดจากระบบเดิม — เอกสาร `Program-Spec_SHRINE_v1.docx`
  (มีภาพหน้าจอแนบในเอกสาร + ต้นฉบับแก้ไขได้ใน Figma)
- **62 เส้น API** (เดิม 63 — ถอด `2.5.x` รูปภาพออกไปใช้ api-image 2026-11-06 · คืน `2.5.1` อ่านรูป 2026-12-02 · เพิ่ม `3.4.1`/`3.4.2` สำหรับระบบพิจารณาคำร้องกลาง 2026-11-27) ออกแบบใหม่จาก 32 เส้นเดิม (โค้ดจริงมี 49 เส้น) — เอกสาร `API-Spec_SHRINE_v1.xlsx`
- **Task Backlog 70 task** แบ่ง 10 sprint (~19 สัปดาห์) — งานฝั่ง Backend มี **16 task (BE-01…BE-16)**
  รวม **~57 คน-วัน** (`BE-01` เดิมประเมินไว้ 0.5 คน-วัน — หลังตรวจสอบ `web-request-family` แล้วพบว่าเข้าใจ
  ผิดไปในรอบแก้ไขก่อนหน้า ขอบเขตจริงใกล้เคียงประมาณการเดิม เพราะงานส่วนใหญ่ที่คิดว่าต้อง build เพิ่มนั้น web
  เรียกตรงเอง ไม่ผ่าน backend — ดูหมายเหตุด้านล่าง · `BE-04` ปรับ 2026-09-10 จาก 6.0→9.0 คน-วัน สำหรับฟีเจอร์
  บันทึกทีเดียว — ดูหมายเหตุ ★ ที่ §4)
- ตรวจสอบความถูกต้องข้ามเอกสารทั้งหมดแล้ว (เลข API / เลขหน้าจอ / dependency ตรงกันทุกไฟล์)

> **หมายเหตุสำคัญ — กลุ่ม `1.1` (8 เส้น, ระบบร่วม) — แก้ไข 2026-09-09 หลัง checkout `api-request-family`
> ไปที่ branch `sit`/`develop` (ของเดิมยังอ้าง branch ที่ไม่ใช่ล่าสุด ทำให้ตัวอย่างไม่ตรงกับ implementation
> จริง) — **แก้ไขรอบที่ 2 หลังตรวจ `web-request-family` (ตัวอย่างฝั่ง web ที่เพิ่ม checkout เข้ามา):
> ภาพรวมสถาปัตยกรรมของกลุ่มนี้เปลี่ยนไปจากที่เขียนไว้รอบแรก** — สรุปใหม่ทั้งหมดด้านล่างนี้แทนของเดิม:
>
> **หลักการสำคัญที่สุด: web เรียกกลุ่ม `1.1` ตรงเองเป็นหลัก ไม่ผ่าน api-shrine** เพราะ web + API ทั้งหมด
> (ของ shrine เองและของส่วนกลาง) อยู่หลัง gateway โดเมนเดียวกัน (`e-service4.bora.dopa.go.th`) — ยืนยันจาก
> `web-request-family/app/api/tabdb.ts`, `docctl.ts`, `population.ts`, `marry.ts`, `auth.ts` ที่เรียก
> `/api/...` แบบ relative ตรง ๆ ผ่าน axios instance เดียว (`baseURL: "/"`, ไม่มี env host แยก) โดยไม่ผ่าน
> backend ของโปรเจกต์ตัวเองเลย (`api-request-family-app`) — มีแค่ business API ของโปรเจกต์เอง
> (`app/api/reqfam.ts` → `/api/civil-relational/reqfam/v1`) เท่านั้นที่ผ่าน backend · สำหรับศาลเจ้า แปลว่า
> **web-shrine (เมื่อสร้างขึ้น) ก็ควรเรียกกลุ่ม `1.1` ตรงเองเช่นกัน ไม่ต้องให้ api-shrine เป็นตัวกลาง**
>
> - **`1.1.1` (SSO login info):** ยังใช้ pattern เดิม — `jwt-middleware`/`jwt-redis-middleware` (backend)
>   เรียกตอนสร้าง session · `web-request-family/app/api/auth.ts` ก็มี `getUserInfo()` เรียก
>   `/api/sso/login/v1/info` ตรงจาก web อีกชั้นสำหรับดึงข้อมูล user มาแสดงผล — **ไม่ต้องสร้างอะไรเพิ่มฝั่ง
>   backend**
> - **`1.1.2` (rcode) / `1.1.3` (catm) / `1.1.6` (occu) — ใช้สำหรับ dropdown/lookup บนฟอร์ม:**
>   `web-request-family/app/api/tabdb.ts` เรียก **ตรงจาก web** ที่ prefix `/api/tabdb/tabdb/v1/...`
>   (path กลาง ใช้ร่วมกันทุกโปรเจกต์ ไม่ต้องมี `/reqfam/`หรือ `/shrine/` ในนั้น) — **ไม่ต้องสร้าง
>   repository ใน `api-shrine-internal` สำหรับกรณี dropdown/lookup แบบนี้เลย** (ยกเลิกคำแนะนำเดิมที่ให้
>   สร้าง `tabdb-repository.ts`) ส่วนที่ยังพบจริงคือ Oracle cross-schema JOIN ตรงไปที่ schema `TABDB`
>   (`TABDB.RCODE`/`TABDB.VRCODE` ยืนยันแล้วใน `abroad-repository.ts`/`request-repository.ts`) แต่นั่นคือ
>   การ **enrich ข้อมูลที่บันทึกไว้แล้ว** ตอนดึงข้อมูลกลับมาแสดง (เช่น แปลง rcode เป็นชื่อสำนักทะเบียนตอน
>   list รายการที่บันทึกไปแล้ว) — คนละกรณีกับ dropdown search ที่ web เรียกตรง อย่าสับสนสองกรณีนี้ ·
>   `TABDB.CATM`/`TABDB.OCCU` (ชื่อตาราง join ฝั่ง enrich) ยังไม่มีตัวอย่างจริงยืนยัน ต้องถาม DBA/SA ก่อน
>   ถ้าจะทำ enrich จริง
> - **`1.1.7` (gendocctl — ขอเลขที่ใบคำร้อง) — มี 2 จังหวะที่ต้องเรียกคนละที่:**
>   1. **ขอเลข "ตัวอย่าง/preview" — web เรียกตรงเอง** ผ่าน `GET /api/civil-relational/docctl/v1/next/{docPlace}/{docReg}/{docType}/{docTypeSub}`
>      (ดู `web-request-family/app/api/docctl.ts` ฟังก์ชัน `getDocId()` + การใช้งานจริงใน
>      `RegisterForm.vue` → `acquireDocId()`: web ขอเลขมาก่อน โชว์ให้ผู้ใช้ยืนยัน แล้วค่อยส่งเลขนั้นแนบไปกับ
>      payload ตอนบันทึก) — **ไม่ต้องสร้าง endpoint หรือ repository ฝั่ง `api-shrine-internal` สำหรับขั้นตอนนี้**
>   2. **ยืนยัน/persist เลขที่ใช้จริงตอนบันทึกคำขอสำเร็จ — ต้องทำฝั่ง backend (`api-shrine-internal`)**
>      เพื่อล็อกเลขไม่ให้ซ้ำ (กรณีมีคนเปิดฟอร์มพร้อมกัน) — ตัวอย่างจริงคือ `api-request-family-internal`:
>      `request-service.ts` เรียก `docctlService.addOrUpdateDocctl(...)` ทันทีหลัง insert แถวคำขอสำเร็จ
>      (`docctl-repository.ts`/`docctl-service.ts`) — งานนี้ควรอยู่ใน service ที่สร้างคำขอจริง (`2.1`
>      คำขอ → `BE-12`) **ไม่ใช่ `BE-01`**
>   - REST contract ปัจจุบัน (ยืนยัน 9/9/2026 จาก `API-GENDOCCTL(gen_docctl).csv` — ใหม่กว่า pattern axios
>     เดิมใน `docctl-repository.ts`): base URL `https://{{URL}}/api/civil-relational/docctl/v1/` —
>     `POST /` เพิ่มใหม่ (201/400) · `PUT /{docPlace}/{docReg}/{docType}/{docTypeSub}` แก้ไข (202/400) ·
>     `GET /{docPlace}/{docReg}/{docType}/{docTypeSub}` ดึงข้อมูลตาม PK (200, body `docctl_info`) ·
>     `GET /next/{docPlace}/{docReg}/{docType}/{docTypeSub}` ขอเลขถัดไปแบบ atomic (body `{documentId}`) ·
>     `GET /by-place-reg?docPlace=&docReg=` ดึงรายการทั้งหมด — PK จริงคือ `(DOC_PLACE char5, DOC_REG num2,
>     DOC_TYPE num2, DOC_TYPE_SUB num2)` ตรงกับลำดับ path segment (จาก `wfamly(GEN_DOCCTL).csv`)
>   - `docReg` มีค่าที่นิยามแล้ว `1,2,3,4,5,6,9` (family = 1 ยืนยันทั้งจาก backend และจาก
>     `web-request-family/app/api/docctl.ts` ที่ default `docReg = 1`) — เอกสารเดิมระบุ `docReg = 5`
>     สำหรับศาลเจ้า แต่ **คำอธิบายภาษาไทยในไฟล์ csv ที่แนบเสียหายทั้งหมด (ตัวอักษรกลายเป็น `?`) ยืนยันไม่ได้
>     100% ต้องขอไฟล์ต้นฉบับที่ไม่เสียหายจาก SA/DBA ก่อน**
>   - `DOC_LASTDOCID` (num13) มีอย่างน้อย 2 รูปแบบต่างกันตาม `DOC_TYPE` (running 6 หลัก + ปี พ.ศ. 7 หลัก,
>     หรือ running 9 หลัก + เดือนปี 4 หลัก) — ต้องขอ SA/DBA ยืนยันรูปแบบที่ใช้จริงสำหรับศาลเจ้าก่อนเขียนโค้ด
>     format เลขที่ · ห้าม cache ผลลัพธ์ `/next/` เด็ดขาดเพราะเป็นการจองเลขรันแบบ atomic ทุกครั้งที่เรียก
> - `1.1.4`/`1.1.5` (ORS — ยืนยันจาก `population.ts` ว่า web เรียกตรงเองเช่นกัน ที่
>   `/api/civil/cer-population/v1/...`) และ `1.1.8` (idcard smart card) **สันนิษฐานว่า web เรียกตรงเองเช่นกัน
>   ตามรูปแบบเดียวกันทั้งกลุ่ม** — แต่ยังไม่มีตัวอย่างโค้ดยืนยันตรง ๆ สำหรับ `1.1.8` ควรตรวจอีกครั้งก่อนพัฒนา
>   จริง (การอ่านบัตรเองต้องทำที่เครื่องเจ้าหน้าที่ผ่าน local agent/SDK เสมอ ดู `@cdglib/js-agent-smartcard`
>   ใน `web-request-family/package.json` — ไม่เกี่ยวกับ backend เลย)
>
> **สรุปผลต่องาน `BE-01`:** กลับไปใกล้เคียงนิยามเดิม (ตรวจสอบ config ให้เรียกได้ครบ) มากกว่าที่เขียนไว้ในรอบ
> แก้ไขที่แล้ว — **ไม่ต้องสร้าง `tabdb-repository.ts`** เพราะ web เรียกตรง งานฝั่ง backend ที่แท้จริงของกลุ่ม
> `1.1` มีเพียงส่วน "ยืนยัน/persist เลขที่ docctl" ซึ่งควรนับรวมอยู่ใน `BE-12` (โมดูล `2.1` คำขอ) ไม่ใช่
> `BE-01` — ปรับผลกระทบ: `BE-01` ประมาณการเดิม 0.5 วันน่าจะใกล้เคียงความจริงอีกครั้ง (รอ SA ยืนยัน) ·
> รายละเอียดเพิ่มเติมดูหัวข้อ 8 ใน `skills/scaffold-shrine-api-module/SKILL.md`

**สิ่งที่ต้องทำต่อตอนนี้:** เขียนโค้ด backend จริงตาม spec ข้างต้น — นี่คืองานที่เอกสารนี้วางแผนให้

---

## 2. สถาปัตยกรรม

```
[Browser] ─→ web (Nuxt SPA) ─→ api-app (gateway, domain เดียวกับ web)
                                   └─→ api-internal (อยู่ที่อื่น, ภายในเท่านั้น)
```

- `api-app` = gateway — auth (JWT+redis), forward request ไป `api-internal`, **ไม่มี business logic**
- `api-internal` = business logic จริง + ต่อ Oracle DB (ไม่เปิด public)
- **web ห้ามเรียก api-internal ตรง** ทุก request ผ่าน `api-app` เสมอ
- ทั้งสอง repo (package name `api-shrine` ทั้งคู่) สร้างจาก `TEMPLATE/api-app` และ `TEMPLATE/api-internal`
  เวอร์ชัน **`0.8.0-template`** — **สร้างจริงแล้ว** ที่ `SourceCode_MOI4/api-shrine-app` และ
  `SourceCode_MOI4/api-shrine-internal` บน branch `feature/moi4`

### Tech stack (backend)

| สิ่งของ | ค่า |
|---|---|
| Runtime | Bun |
| Framework | Express (TypeScript) |
| Validation | Zod (schema + validate middleware, `safeParse` → 400 ถ้าไม่ผ่าน) |
| Auth | JWT (cookie) + middleware · api-app มี redis สำหรับ session |
| Logging | Winston + Morgan — รูปแบบ `[ClassName] [methodName] called` |
| Tracing | OpenTelemetry — เปิด span ทุก public method |
| DB (api-internal) | Oracle ผ่าน `oracle-config.ts` |
| Error | ลำดับชั้น `ResponseError` (status มาตรฐาน + ข้อความไทย) |

### Layered architecture (ทุก module)

```
router → controller → service → repository → (DB หรือ axios ไป api-internal)
                          ↑
              schema (Zod) + validate (middleware)
```

- **router**: ผูก path กับ controller + validate middleware — `getRouter(routerConfig, middlewares[])` (signature 0.8.0)
- **controller**: รับ req/res, แปลง param, เรียก service, **ไม่มี business logic**
- **service**: business logic, map model↔data, โยน `ResponseError` ที่เหมาะสม
- **repository (api-app)**: `extends APIBaseRepository` — มี `this.axiosInstance`, `this.handleError(error)`,
  `healthCheck()/ready()` ให้แล้วในตัว **ห้ามเขียน axios error handling เอง**
- **repository (api-internal)**: query Oracle ผ่าน `oracle-config`
- ทุก layer มี `index.ts` (barrel) สำหรับ re-export + wiring `getInstance`

### Middleware กลาง (ผูกที่ `src/index.ts` เท่านั้น ไม่ใช่ระดับ module)

- **api-app**: `jwtMiddleware` → `jwtRedisMiddleware` → `userPermissionMiddleware` → *(optional)* `userAgentMiddleware`
- **api-internal**: `requestMiddleware` + `userAgentMiddleware(getSpan)` (เปิดใช้จริง — ไม่ผ่าน = `403`)
- Healthcheck: `GET /health/live` (204) · `GET /health/ready`

### มาตรฐาน Error / Response

| Status | ใช้เมื่อ | ข้อความ default |
|---|---|---|
| 200 | สำเร็จ (GET/PUT) | — |
| 201 | สร้างสำเร็จ (POST) | — |
| 204 | ลบสำเร็จ (DELETE) | — |
| 400 | validate ไม่ผ่าน | ข้อมูลไม่ถูกต้อง |
| 401 | ไม่ได้ login | ไม่มีสิทธิ์เข้าถึง |
| 403 | ไม่มีสิทธิ์ใช้บริการ | ถูกปฏิเสธการเข้าถึง |
| 404 | ไม่พบข้อมูล | ไม่พบข้อมูล |
| 409 | ข้อมูลขัดแย้ง (ซ้ำ/สถานะไม่ถูก) | ข้อมูลขัดแย้งกัน |
| 500 | error ภายใน | ข้อผิดพลาดภายในเซิร์ฟเวอร์ |

body มาตรฐาน: `{ "errorMessage": "<ข้อความไทย>" }`

---

## 3. รายการ API ทั้ง 62 เส้น แบ่งตามโมดูล

เลข API รูปแบบ `X.X.X` (กลุ่ม.โมดูล.ลำดับ) — กลุ่ม 1 = เรียกระบบภายนอก (8 เส้น) · กลุ่ม 2 = refactor
จากของเดิม (44 เส้น) · กลุ่ม 3 = ออกแบบใหม่ (10 เส้น: summary, rental-eligibility, rental-config
cascade, รายงาน 4 เส้น, health check, approvals 2 เส้นสำหรับระบบพิจารณาคำร้องกลาง)

| โมดูล | จำนวนเส้น | ชื่อโมดูล | ตัวอย่างเส้นแรก |
|---|:--:|---|---|
| `1.1` | 8 | ระบบร่วม (SSO, จังหวัด/อำเภอ, บ้าน, บุคคล ฯลฯ) — **มีอยู่แล้ว ไม่ต้องพัฒนาใหม่** (ดูหมายเหตุด้านบน) | ข้อมูลผู้ใช้งานที่เข้าสู่ระบบ |
| `2.1` | 7 | คำขอ (Request) | เพิ่มข้อมูลคำขอ |
| `2.2` | 9 | ทะเบียนศาลเจ้า | ค้นหารายการศาลเจ้า |
| `2.3` | 3 | ผู้จัดการปกครอง | ค้นหารายชื่อผู้จัดการปกครอง/ผู้ตรวจตราสอดส่อง |
| `2.4` | 4 | ทรัพย์สิน | ค้นหารายการทรัพย์สินของศาลเจ้า |
| `2.5` | 1 | รูปภาพ (**อ่านอย่างเดียว** — คืนกลับมา 2026-12-02) — gateway `api-shrine-app` เรียก **api-image-internal ตรง** (`INTERNAL_API_IMAGE_URL`); เพิ่ม/แก้/ลบ (`2.5.2`–`2.5.4`) ยังถอดออก ใช้ api-image ผ่าน `@cdtlib/vuetify-scanner` (ดู `SHARED-APIS-REFERENCE.md` §4) | ค้นหารูปภาพของศาลเจ้า/ทรัพย์สิน |
| `2.6` | 5 | การเช่า | ค้นหารายการเช่าของทรัพย์สิน |
| `2.7` | 10 | ตารางรหัสการเช่า (วัตถุประสงค์/อัตรา/ทำเล/อายุสัญญา) | ค้นหาวัตถุประสงค์การเช่า |
| `2.8` | 3 | บัญชีรายรับ-รายจ่าย | ค้นหารายการบัญชีรายรับ-รายจ่าย |
| `2.9` | 2 | ศาลเจ้าดีเด่น | ค้นหารายการศาลเจ้าดีเด่น |
| `3.1` | 3 | เพิ่มประสิทธิภาพ (ใหม่) | ดึงข้อมูลศาลเจ้าแบบรวม (Summary) |
| `3.2` | 4 | รายงาน (ใหม่) | รายงานสารบัญศาลเจ้า |
| `3.3` | 1 | ระบบ | Health check |
| `3.4` | 2 | การพิจารณาคำขอ — ระบบพิจารณาคำร้องกลาง web-approval-officer (ใหม่ 2026-11-27) | รายการคำขอสำหรับพิจารณา (`GET /approvals`) |

รายละเอียด request/response/field DB ของทุกเส้น อยู่ใน `API-Spec_SHRINE_v1.xlsx` (คอลัมน์ FIELD DB
อ้างจาก `Database/shrinedb.xlsx` โดยตรง — ถ้าพบฟิลด์ที่ไม่ตรง ให้ยึด shrinedb.xlsx เป็นหลักและแจ้ง SA)

---

## 4. ลำดับการสร้าง — งาน Backend 16 task (BE-01…BE-16)

เรียงตาม dependency จริง (ทำตามลำดับนี้ได้เลย ไม่ต้องรอ Frontend):

| ลำดับ | Task | Sprint | งาน | ต้องรอ | วัน | เส้น API ที่เกี่ยวข้อง |
|:--:|---|:--:|---|---|:--:|---|
| 1 | `INF-01` | 0 | ✅ สร้าง repo `api-shrine-app` และ `api-shrine-internal` จาก `TEMPLATE` 0.8.0 (เสร็จแล้ว — อยู่ที่ `SourceCode_MOI4/`, branch `feature/moi4`) | - | 2.0 | - |
| 2 | `INF-02` | 0 | เชื่อมต่อ Oracle + ตั้งค่า middleware กลาง | INF-01 | 2.0 | - |
| 3 | `INF-03` | 0 | ตั้งค่า api-mock ให้ Frontend พัฒนาขนานได้ | INF-01 | 1.0 | - |
| 4 | `BE-01` | 1 | ตรวจสอบ/เชื่อมต่อ config API กลุ่มที่ 1 ให้ครบ (แก้ไข 2026-09-09 อีกครั้ง — หลังตรวจ `web-request-family` พบว่า web เรียก tabdb/docctl(`/next/`)/ORS ตรงเองอยู่แล้ว **ไม่ต้อง build repository ใหม่ใน `BE-01`** — ดูหมายเหตุ §1) | INF-02 | 0.5 | `1.1.x` (8 เส้น) |
| 5 | `BE-02` | 1 | ✅ API ตารางรหัสการเช่า (วัตถุประสงค์/อัตรา/ทำเล/อายุสัญญา) (เสร็จแล้ว) | BE-01 | 5.0 | `2.7.1`–`2.7.10` |
| 6 | `BE-03` | 1 | ✅ **API ดึงตารางรหัสการเช่าแบบลำดับชั้น (Cascade)** (เสร็จแล้ว) | BE-02 | 2.0 | `3.1.3` |
| 7 | `BE-04`★ | 2 | ✅ API ทะเบียนศาลเจ้า **+ บันทึกทีเดียว (officers[]/assets[]/assets[].rentals[]) แบบ all-or-nothing** (เสร็จแล้ว — ดูหมายเหตุ ★ ด้านล่าง) | BE-01, BE-02 | 9.0 | `2.2.1`–`2.2.9` |
| 8 | `BE-06` | 3 | ✅ API ผู้จัดการปกครอง/ผู้ตรวจตราสอดส่อง (เสร็จแล้ว — editData เท่านั้น, createData ใช้ insert logic ที่ทำไว้แล้วใน `BE-04`★) | BE-04 | 3.0 | `2.3.1`–`2.3.3` |
| 9 | `BE-07` | 3 | ✅ API ทรัพย์สิน (เสร็จแล้ว — editData เท่านั้น, createData ใช้ insert logic ที่ทำไว้แล้วใน `BE-04`★) | BE-04, BE-02 | 4.0 | `2.4.1`–`2.4.4` |
| 10 | `BE-05` | 3 | ✅ **API ดึงข้อมูลศาลเจ้าแบบรวม (Shrine Summary)** (เสร็จแล้ว) | BE-04, BE-06, BE-07 | 2.0 | `3.1.1` |
| 11 | `BE-08` | 4 | ✅ **API การเช่าทรัพย์สิน พร้อมกฎ purpose+rate+site** (เสร็จแล้ว — editData เท่านั้น, createData ใช้ insert logic ที่ทำไว้แล้วใน `BE-04`★ ซึ่งข้ามเช็ค `3.1.2` เพราะทรัพย์สินยังไม่มี ID จริง) | BE-07, BE-02 | 5.0 | `2.6.1`–`2.6.5` |
| 12 | `BE-09` | 4 | ✅ **API ตรวจสอบความพร้อมให้เช่าของทรัพย์สิน** (เสร็จแล้ว) | BE-08 | 1.5 | `3.1.2` |
| 13 | `BE-10` | 5 | ✅ API อ่านรูป `2.5.1` (**เสร็จ 2026-12-02** — gateway เรียก api-image-internal ตรง) · ⛔ ~~เพิ่ม/แก้/ลบรูป~~ (**ยกเลิก 2026-11-06** ย้ายไป api-image) | BE-04, BE-07 | 0 | `2.5.1` · ~~`2.5.2`–`2.5.4`~~ |
| 14 | `BE-11` | 5 | ✅ **API บัญชีรายรับ-รายจ่าย** (เสร็จแล้ว — กฎธุรกิจข้อ 8 เฉพาะ 1099 ตรวจที่ gateway) | BE-04 | 3.0 | `2.8.1`–`2.8.3` |
| 15 | `BE-12` | 6 | ✅ **API คำขอ ส่วนบันทึกและค้นหา** (เสร็จแล้ว — เรียกยืนยัน/persist เลขที่ผ่าน gendocctl หลัง insert สำเร็จ) | BE-04, BE-06, BE-07 | 6.0 | `2.1.1`–`2.1.4` |
| 16 | `BE-13` | 7 | ✅ **API คำขอ ส่วน workflow การพิจารณา** (เสร็จแล้ว — `2.1.6` ออกเลขทะเบียน/สร้างศาลเจ้าจริงเฉพาะ requestType=1 · `2.1.7` source=center ตรวจสิทธิ์ที่ gateway · 2026-11-27 `2.1.6` ย้าย path ไป `/approvals` และเพิ่มการกันพิจารณาซ้ำใน `BE-16`) | BE-12 | 5.0 | `2.1.5`–`2.1.7` |
| 17 | `BE-14` | 8 | 🟡 **API รายงาน 4 เส้น** (เสร็จ `3.2.1`-`3.2.2` — `3.2.3`/`3.2.4` รอแบบรายงานจริงจากลูกค้า, `format=pdf` ยังไม่ทำ) | BE-04, BE-07, BE-11 | 5.0 | `3.2.1`–`3.2.4` |
| 18 | `BE-15` | 8 | ✅ **API ศาลเจ้าดีเด่น** (เสร็จแล้ว) | BE-04 | 2.0 | `2.9.1`–`2.9.2` |
| 19 | `BE-16` | 7 | ✅ **API สำหรับระบบพิจารณาคำร้องกลาง (web-approval-officer)** (เสร็จแล้ว 2026-11-27 — unit test ผ่านทั้ง 2 repo · รอทดสอบกับ Oracle dev) — `3.4.1` รายการ / `3.4.2` รายละเอียด (ใหม่) + ย้าย `2.1.6` เป็น `PATCH /approvals/{rcode}/{id}` (lock แถว + `409 ALREADY_DECIDED`) · ตรวจ EMP_DB หลักที่ 33 ที่ `ApprovalController` ของ api-app · `2.1.2` คืนผลพิจารณาเพิ่ม · `2.1.1` เติม `EMP_NAME` | BE-13 | 3.0 | `3.4.1`, `3.4.2`, `2.1.6` |

> **จุดสำคัญที่สุด:** `BE-08` + `BE-09` (Sprint 4) คือหัวใจของกฎธุรกิจ — ดูข้อ 5

> ★ **หมายเหตุ 2026-09-10 — `BE-04` ขยายเป็น "บันทึกทีเดียว" (เฉพาะตอนสร้างศาลเจ้าใหม่ครั้งแรก, PS-19
> โหมด createData เท่านั้น — โหมดแก้ไขข้อมูล/editData ไม่กระทบ ยังคงแยกบันทึกทีละหน้าจอเหมือนเดิม):**
>
> - `2.2.4` (`POST /shrines`) รับ payload ขยายเพิ่ม `officers[]` (0..n) และ `assets[]` (0..n, แต่ละตัวมี
>   `rentals[]` ซ้อนอยู่ 0..n) แล้ว insert ต่อเนื่อง **ศาลเจ้า → ผู้จัดการปกครอง → ทรัพย์สิน → สัญญาเช่า**
>   ทั้งหมดในทรานแซกชัน Oracle เดียว **แบบ all-or-nothing** — พังจุดใดจุดหนึ่ง rollback ทั้งหมด และ response
>   (`400`/`409`) ต้องคืน `failedStep` (เช่น `"assets[1].rentals[0]"`) + `failedField` (schema
>   `ErrorWithStep` ใน `openapi.yaml`) ให้ frontend ชี้เป้าได้ — ดูรายละเอียดเต็มที่ `API-SPEC.md` (หมายเหตุ ★
>   หลังตาราง API กลุ่มที่ 2), `API-Spec_SHRINE_v1.xlsx` แถว `2.2.4`, และ `Program-Spec_SHRINE_v1.docx`
>   PS-19 ข้อ 11-13
> - รายการ rental ที่ซ้อนมาต้องอ้าง `purposeId`/`rate`/`siteId` ที่**มีอยู่แล้วเท่านั้น** (ดึงมาก่อนหน้าด้วย
>   `3.1.3` ที่ frontend) — **ห้าม** สร้าง purpose/rate/site ใหม่ผ่านเส้นนี้ (ยังคงต้องผ่าน `2.7.x`/`BE-02`
>   ตามเดิม) — เพราะเหตุนี้ `BE-04`★ จึงเพิ่ม dependency บน `BE-02` (ต้องอ่านตาราง rate ที่มีอยู่เพื่อ validate)
> - **ผลกระทบต่อ `BE-06`/`BE-07`/`BE-08`:** สามงานนี้ยังต้องสร้างตามเดิมสำหรับ**โหมดแก้ไขข้อมูล
>   (editData)** — ค้นหา/รายละเอียด/ปรับปรุง (`2.3.1/.3`, `2.4.1/.2/.4`, `2.6.1/.2/.4/.5`) แต่**ไม่ต้อง
>   implement insert logic ซ้ำ** สำหรับ "สร้างรายการใหม่ตอนสร้างศาลเจ้าครั้งแรก" เพราะ `BE-04`★ ทำ insert
>   (`2.3.2`/`2.4.3`/`2.6.3` ในกรณี createData) ไว้ให้แล้ว — **แนะนำให้แยก insert logic ของแต่ละ entity
>   (officer/asset/rental) เป็น service function ใช้ร่วมกันได้** ระหว่าง `2.2.4` (เรียกวนหลายรายการในทราน
>   แซกชันเดียว) กับเส้นเดี่ยว `2.3.2`/`2.4.3`/`2.6.3` (เรียกทีละรายการตอน editData) เพื่อไม่ให้โค้ดซ้ำ —
>   ทำให้ `BE-06`/`BE-07`/`BE-08` เบาลงกว่าประมาณการเดิมเล็กน้อย แต่ยังคงวันประมาณการเดิมไว้ก่อน (ยังไม่ปรับลด
>   เพราะต้องดูของจริงตอน implement ก่อนว่า refactor ร่วมกันได้มากแค่ไหน)
> - `BE-04`★ วันประมาณการปรับจาก 6.0 → **9.0 คน-วัน** (รวมงาน insert-logic ของอีก 3 entity ที่ยกมารวมไว้ที่นี่)
>   — Task Backlog xlsx ยังไม่ได้ปรับตัวเลขนี้ ให้ผู้ดูแล sprint plan ปรับ `TASK-BACKLOG_SHRINE_v1.xlsx` ตาม

---

## 5. กฎธุรกิจที่ต้องบังคับจริงในโค้ด (จาก `WORKFLOW.md` §10)

| # | กฎ | บังคับที่ (API) | ผลเมื่อไม่ผ่าน |
|:--:|---|---|---|
| 1 | **ทรัพย์สินต้องกำหนด วัตถุประสงค์ + อัตรา + ทำเล ครบ ก่อนทำสัญญาเช่า** — นี่คือกฎสำคัญที่สุดของระบบ (ของเดิมไม่บังคับ) | `3.1.2` ตรวจสอบความพร้อม (ให้ frontend ปิดปุ่ม) + `2.6.3` เพิ่มการเช่า (ตรวจซ้ำฝั่ง server) | `409` `"ทรัพย์สินยังไม่ได้กำหนดอัตราค่าเช่า"` |
| 2 | ไม่ระบุศาลเจ้าในคำขอ = ถือเป็นการขอตั้งศาลเจ้า | ตรรกะฝั่ง service ของ `2.1.x` | ตัวเลือกความประสงค์เหลือ "ขอตั้งศาลเจ้า" |
| 3 | เลขทะเบียนศาลเจ้าใหม่ต้องไม่ซ้ำ | `2.2.4`, `2.2.8` | `409` `"เลขทะเบียนศาลเจ้าซ้ำกับรายการที่มีอยู่แล้ว"` |
| 4 | รายการศาลเจ้าดีเด่นต้องไม่ซ้ำ (ศาลเจ้า + ปี) | `2.9.2` | `409` |
| 5 | อัตราค่าเช่า ราคาเริ่มต้นต้องไม่มากกว่าราคาสูงสุด | `2.7.5`, `2.7.6` (ตรวจด้วย Zod ได้เลย) | `400` |
| 6 | จำนวนเงินขอเบิกต้องไม่เกินยอดคงเหลือ | service ของ `2.1.x` (ขอเบิกจ่าย) | แจ้งเตือน |
| 7 | จำหน่ายระดับส่วนกลาง (`source=center`) ต้องมีสิทธิ์ส่วนกลาง | `userPermissionMiddleware` | `403` |
| 8 | บัญชีรายรับ-รายจ่ายเฉพาะสำนักทะเบียน 1099 | สิทธิ์ที่ API `2.8.x` | `403` |
| 9 | กลุ่มสิทธิ์ตรวจสอบข้อมูล (2) ห้ามบันทึกทุกกรณี | `userPermissionMiddleware` ทุก POST/PUT/DELETE | `403` |
| 10 | ผู้ทำรายการต้องมาจาก JWT ไม่รับจาก body | ทุก API ที่บันทึกข้อมูล | service เขียนทับค่าที่ client ส่งมาด้วยค่าจาก JWT เสมอ |
| 11 | ปุ่มบันทึกในระบบจัดการข้อมูลแสดงเฉพาะเมื่อพื้นที่ผู้ใช้ตรงกับศาลเจ้า หรือเป็นส่วนกลาง | ตรวจสิทธิ์ที่ service | ปฏิเสธ/ซ่อนฝั่ง frontend |

**ข้อควรระวังเพิ่มเติม:**
- รูปแบบวันที่ในฐานข้อมูลเดิมเป็น `num(8)` พ.ศ. รูปแบบ `YYYYMMDD` — แปลงเป็น ISO ที่ **ชั้น service**
  เท่านั้น อย่าให้ repository ส่งค่าดิบออกไป
- ตารางบางตัวมี composite key (เช่น `TAB_SHRINE_IMG` PK = `(SHRINE_ID, FILE_ID)`, AK = `(SHRINE_ID, IMG_TYPE)` — ตารางนี้จัดการโดย api-image แล้ว)
  — ดูโครงสร้างจริงใน `Database/shrinedb.xlsx` ก่อนเขียน repository เสมอ
- ระบบเก่ามี JWT hard-code อยู่ใน `GEN-SHRINEREQ/src/App.vue` และ `GEN-CHECK-SHRINE/src/App.vue` —
  **ห้ามเอาแนวทางนี้มาใช้ในระบบใหม่เด็ดขาด**
- ระบบเก่าใช้ pattern `?action=1,2,3,90,99` overload หลายอย่างบน route เดียว — ระบบใหม่ใช้ REST ตาม
  `API-SPEC.md` เท่านั้น (resource พหูพจน์, สถานะเป็น sub-resource เช่น `/cancellation`)
- `PS-40`, `PS-41` (รายงาน 2 ฉบับ) ระบบเดิมมีหน้าจอแต่โค้ดไม่เคยทำงานจริง — ต้องขอแบบรายงานจริงจากผู้ใช้
  ก่อนพัฒนา `3.2.3` / `3.2.4` (อย่าพัฒนาไปตามที่เดา)
- **`groupType` vs `groudType` (ตัดสินใจแล้วใน `BE-02`):** คอลัมน์ DB จริงชื่อ `GROUD_TYPE` (สะกดผิด แก้ไม่ได้
  เพราะเป็น production column) — โค้ด/field ชื่อ API ทุกที่ให้ใช้ `groupType` (สะกดถูก) เสมอ ยกเว้นตอนอ้างอิง
  ชื่อคอลัมน์ Oracle ตรง ๆ ในฝั่ง repository (SQL string) ที่ต้องคงเป็น `GROUD_TYPE` ตามฐานข้อมูลจริง

---

## 6. Playbook การขึ้น API module ใหม่ (ทำตามนี้ทุกโมดูล)

มี skill ช่วยอยู่แล้วที่ `skills/scaffold-shrine-api-module/` (อัปเดตแล้วให้อ้างอิง `api-request-family-app` ซึ่ง
เป็นโค้ดจริงที่ implement เสร็จ ไม่ใช่แค่ template เปล่า) — ถ้า Claude Code ตัวเดียวกับที่มี skill นี้ติดตั้งอยู่
ให้เรียก skill ได้เลย (พิมพ์ทำนอง "implement module rental ใน api-shrine-app ตาม API-SPEC") ถ้าไม่มี ให้ทำตาม
ขั้นตอนนี้ด้วยมือ:

1. อ่านไฟล์ต้นแบบ **โค้ดจริงที่เสร็จแล้ว** ก่อนสร้างเสมอ — อย่าเดา pattern จากความจำ:
   `api-request-family-app/src/{router,controller,service,repository,schema,validate,type}/request-*`
   (ฝั่ง `api-internal` ยังไม่มีตัวอย่างจริง ใช้ `TEMPLATE/api-internal/src/repository/example-repository.ts`
   แทนสำหรับ pattern Oracle) แล้วตั้งชื่อไฟล์ใหม่ตาม domain (เอกพจน์ kebab-case เช่น `shrine`, `rental`,
   `account-entry`)
2. **ข้อควรระวัง:** `request-repository.ts` ตัวอย่างจริงไม่ได้ extend `APIBaseRepository` (โค้ดเก่ากว่า base
   class) — โมดูลใหม่ต้อง extends เสมอ ดูรายละเอียดใน skill
3. แก้ Zod schema ให้ตรง field ตาม `API-Spec_SHRINE_v1.xlsx` (`CreateXxxBodySchema`, `UpdateXxxBodySchema`,
   `XxxIdParamSchema`) แล้ว `z.infer` เป็น type
4. กำหนด type ใน `src/type/data`, `src/type/model`
5. **repository (api-app)**: `extends APIBaseRepository`, constructor รับ `(axiosInstance, logger, getSpan)`
   แล้ว `super(axiosInstance, logger)` · ใช้ `this.axiosInstance` เรียก api-internal และ
   `this.handleError(error)` ใน `catch` (ห้ามเขียน axios error handling เอง) · `span.end()` ใน `finally`
6. **repository (api-internal)**: query Oracle ผ่าน `oracle-config`
7. ผูก route ใน `src/router/index.ts` (`getRouter(routerConfig, middlewareOptions)`) + wiring `getInstance`
   ในไฟล์ barrel `index.ts` ของทุก layer
8. **กฎที่ห้ามตัดออก**: singleton `getInstance` · OpenTelemetry span ทุก public method · Winston log
   `[ClassName] [methodName] called` · service โยน `ResponseError` ที่เหมาะสม (404/409/ฯลฯ) · validate
   middleware ใช้ `safeParse` → 400 ถ้าไม่ผ่าน · REST mapping ตาม `API-SPEC.md` (ไม่ใช้ `?action=`)
9. เขียน test คู่กันใน `tests/{router,controller,service,repository}/<domain>-*.test.ts`
10. รันเช็คท้ายสุด: `bun run test` และ lint ในโฟลเดอร์ target

---

## 7. Definition of Done ต่อ endpoint

- โครงสร้าง router → controller → service → repository ครบตาม convention 0.8.0
- มี Zod schema และ validate middleware ทุก endpoint
- repository ฝั่ง api-app extends `APIBaseRepository` และใช้ `this.handleError()`
- เปิด OpenTelemetry span ทุก method · log ด้วย Winston ตามรูปแบบที่กำหนด
- unit test ครบทุก layer (router/controller/service/repository) · **test coverage รวมทั้ง repo ≥ 40%**
- ตอบ status code และ `errorMessage` ตรงตาม §2 (มาตรฐาน Error/Response) และกฎธุรกิจใน §5
- ผ่าน eslint (double quotes, semicolons, kebab-case filename)
- อัปเดต `API-Spec_SHRINE_v1.xlsx` + `API-SPEC.md` + `openapi.yaml` ทันทีถ้ามีการเปลี่ยนแปลงจากที่ออกแบบไว้
  (แจ้ง SA ด้วยทุกครั้ง)

---

## 8. คำสั่งเริ่มต้นที่แนะนำให้บอก Claude Code

```
อ่าน API-BUILD-HANDOFF.md ก่อน — repo api-shrine-app และ api-shrine-internal สร้างแล้วที่
SourceCode_MOI4/ บน branch feature/moi4 · INF-01, BE-02, BE-03, BE-04★, BE-05, BE-06★, BE-07★, BE-08★,
BE-09, BE-11, BE-12, BE-13, BE-15, BE-16 เสร็จแล้ว (BE-10 เหลือเฉพาะ 2.5.1 อ่านรูป — เสร็จแล้ว; เพิ่ม/แก้/ลบรูปย้ายไป api-image), BE-14 เสร็จบางส่วน (2.7.x, 3.1.3, 2.2.x + บันทึกทีเดียว,
3.1.1, 2.3.x, 2.4.x, 2.6.x, 3.1.2, 2.8.x, 2.1.1-2.1.7, 2.9.x, 3.2.1-3.2.2 ครบทั้ง 2 repo,
unit test ผ่าน, commit แล้ว) ต่อด้วย:

1. ตัดสินใจกับลูกค้าเรื่อง 3.2.3/3.2.4 (รายงานส่งเก็บกรม/บัญชีรายรับ-รายจ่าย) — DB ไม่มีคอลัมน์แยกหมวด
   รายรับ-รายจ่ายรองรับเลย ต้องขอแบบรายงานจริงก่อนพัฒนา (ดูรายละเอียดในสถานะปัจจุบันด้านบน) แล้วค่อยเก็บ
   BE-14 ให้ครบ
2. QA-02 → QA-03 ตามลำดับในตาราง §4 ทีละ task

ทุก task ให้ทำตาม Playbook ใน §6 และตรวจ Definition of Done ใน §7 (รวม coverage ≥ 40%) ก่อนบอกว่าเสร็จ
ถ้าเจอฟิลด์ที่ไม่ตรงกับ Database/shrinedb.xlsx หรือกฎธุรกิจที่ไม่ชัดเจน ให้หยุดถามก่อน อย่าเดาเอง
commit งานทีละ module/topic ด้วย git identity ของผู้ใช้จริง (ห้าม claim เป็นงานของ AI) และเขียน commit
message แบบกระชับ
```

---

## 9. เอกสารอ้างอิงฉบับเต็ม (เมื่อต้องการรายละเอียดลึกกว่านี้)

| เรื่อง | ไฟล์ |
|---|---|
| รายละเอียด request/response ทุกเส้น | `docs/01-spec/API-Spec_SHRINE_v1.xlsx`, `docs/01-spec/API-SPEC.md` |
| Business flow แบบเต็ม (diagram) | `docs/01-spec/WORKFLOW.md` |
| แผนงานเต็ม 70 task ทุก sprint | `docs/02-plan/TASK-PLAN.md`, `docs/02-plan/TASK-BACKLOG_SHRINE_v1.xlsx` |
| Convention ทีมแบบเต็ม (frontend + backend) | `CLAUDE.md` (root ของโปรเจกต์) |
| โครงสร้างฐานข้อมูลจริง | `Database/shrinedb.xlsx` |
| หน้าจอที่ API แต่ละเส้นถูกเรียกใช้ | `docs/01-spec/Program-Spec_SHRINE_v1.docx` (คอลัมน์ API ที่ใช้งาน) |
