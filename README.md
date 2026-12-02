# สารบัญเอกสาร — ระบบทะเบียนศาลเจ้า

> จุดเริ่มต้นสำหรับทุกคนที่เข้ามาทำงานกับโปรเจกต์นี้
> อัปเดตล่าสุด: 2026-09-11 · เจ้าของเอกสาร: ทีม SA (Pleum)

---

## เริ่มอ่านจากไหน

| ถ้าคุณเป็น | อ่านตามลำดับนี้ |
|---|---|
| **ผู้บริหาร / PM** | `SUMMARY_SHRINE_v1.docx` → `02-plan/TASK-PLAN.md` → `03-analysis/PM-PLAN-CHECK.md` |
| **Developer (Frontend)** | `01-spec/Screen-API-Map_SHRINE_DRAFT.html` (ผังปุ่ม → API · เปิดดูเร็วที่สุด) → `01-spec/UI-DESIGN.md` → `01-spec/Program-Spec_SHRINE_v1.docx` → `01-spec/FIGMA-SCREENS.md` (ภาพหน้าจอใน Figma) → `01-spec/SHARED-APIS-REFERENCE.md` (วิธีเรียก API กลุ่ม "1.1 ระบบร่วม" ตรง ๆ พร้อมตัวอย่างโค้ดจริง) → `02-plan/TASK-BACKLOG_SHRINE_v1.xlsx` |
| **Developer (Backend)** | `02-plan/API-BUILD-HANDOFF.md` (เริ่มที่นี่ก่อน) → `01-spec/API-Spec_SHRINE_v1.xlsx` → `01-spec/WORKFLOW.md` → `01-spec/openapi.yaml` → `02-plan/TASK-BACKLOG_SHRINE_v1.xlsx` |
| **คนที่เพิ่งเข้าทีม** | `SUMMARY_SHRINE_v1.docx` → `03-analysis/REPO-MAP.md` → `03-analysis/comparison.html` → `01-spec/WORKFLOW.md` |

---

## โครงสร้างโฟลเดอร์

```
docs/
├── README.md                        ← ไฟล์นี้ (สารบัญ)
├── SUMMARY_SHRINE_v1.docx           ← สรุปงานทั้งหมด (ใช้เปิดประชุม)
├── เปิด Figma - ภาพหน้าจอทั้งหมด (Screens).webloc   ← ดับเบิลคลิกเพื่อเปิด Figma ทันที
│
├── 01-spec/                              ── เอกสารสเปก (ส่งมอบ developer)
│   ├── Program-Spec_SHRINE_v1.docx         42 หน้าจอ · Element / Button / Exit criteria / ภาพหน้าจอ
│   ├── API-Spec_SHRINE_v1.xlsx             62 เส้น API · Request / Response / ตัวอย่าง / FIELD DB
│   ├── API-SPEC.md                         สรุป API อ่านเร็ว (sync กับ xlsx)
│   ├── openapi.yaml                        OpenAPI 3.1 · import เข้า Swagger / Postman ได้
│   ├── Screen-API-Map_SHRINE_DRAFT.html    ★ ผังปุ่ม → API (DRAFT) · เปิดในเบราว์เซอร์ · ค้นหา/กรองได้
│   ├── UI-DESIGN.md                        มาตรฐานการออกแบบ UI + ผังหน้าจอ 42 หน้า
│   ├── FIGMA-SCREENS.md                    สารบัญเฟรม Figma 42 หน้าจอ + ลิงก์รายหน้าจอ
│   ├── เปิด Figma - ภาพหน้าจอทั้งหมด (Screens).webloc   ดับเบิลคลิกเพื่อเปิด Figma ทันที
│   ├── WORKFLOW.md                         ลำดับการทำงานของระบบ (business + technical flow)
│   └── SHARED-APIS-REFERENCE.md            คู่มือ "1.1 ระบบร่วม" สำหรับ FE — endpoint จริง + ตัวอย่างโค้ด
│                                             จาก web-request-family · มีส่วนที่ยังต้องสอบถามเพิ่ม
│                                             · §4 รูปภาพ → api-image ผ่าน @cdtlib/vuetify-scanner
│
├── 02-plan/                              ── แผนงาน
│   ├── TASK-BACKLOG_SHRINE_v1.xlsx         70 task · import เข้า Jira / GitLab ได้
│   ├── TASK-PLAN.md                        สรุปแผน 10 sprint + ลำดับการทำหน้าจอ
│   └── API-BUILD-HANDOFF.md                สรุป + แผนสร้าง Backend API 62 เส้น ส่งต่อให้ Claude Code
│
└── 03-analysis/                          ── วิเคราะห์ระบบเดิม / ผลตรวจ
    ├── REPO-MAP.md                         source code แต่ละ repo เป็นระบบอะไร (เก่า 5 → ใหม่ 3)
    ├── PM-PLAN-CHECK.md                    ผลตรวจแผนของ PM (ศาลเจ้าอยู่ section 5)
    ├── api-comparison.html                 เทียบ API-Spec MOI3 vs ใหม่ แบบซ้าย-ขวา
    ├── comparison.html                     เทียบระบบเก่า vs ใหม่ (flow + สถาปัตยกรรม)
    ├── RENTAL-API-VERIFICATION.md          โมดูลการเช่า (2.6/2.7/3.1.2/3.1.3): MOI3↔MOI4↔โค้ดจริง — ยืนยัน implement ครบ
    └── RENTAL-API-FLOW-MAP.html            ★ แผนผัง UI โยงเส้นซ้าย(MOI3)→ขวา(MOI4) ของโมดูลการเช่า · เปิดในเบราว์เซอร์ ชี้/แตะเพื่อไล่เส้น
```

> **ภาพหน้าจอต้นฉบับที่แก้ไขได้อยู่ในไฟล์ Figma** (42 เฟรม หน้า `Screens`) — 🔗 [เปิดไฟล์ Figma ทั้งหมด](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/)
> ดับเบิลคลิกไฟล์ `01-spec/เปิด Figma - ภาพหน้าจอทั้งหมด (Screens).webloc` เพื่อเปิดตรงจากโฟลเดอร์นี้ก็ได้
> ดูลิงก์รายหน้าจอที่ `01-spec/FIGMA-SCREENS.md` หรือในเอกสาร `Program-Spec_SHRINE_v1.docx` หัวข้อ "แบบหน้าจอ (Figma)" ของแต่ละหน้าจอ (ในเอกสารนั้นก็แนบภาพหน้าจอไว้ให้ดูโดยตรงแล้วเช่นกัน)

---

## เอกสารที่เป็นแหล่งความจริง (Source of Truth)

| เรื่อง | ไฟล์ที่ยึด | ไฟล์ที่ generate ตามมา |
|---|---|---|
| สเปก API | `01-spec/API-Spec_SHRINE_v1.xlsx` | `01-spec/API-SPEC.md` · `01-spec/openapi.yaml` |
| สเปกหน้าจอ (ข้อมูล) | `01-spec/Program-Spec_SHRINE_v1.docx` | `01-spec/FIGMA-SCREENS.md` · `01-spec/Screen-API-Map_SHRINE_DRAFT.html` |
| สเปกหน้าจอ (ภาพ) | ไฟล์ Figma หน้า `Screens` (42 เฟรม) | ลิงก์เฟรมในเอกสาร Program-Spec |
| ลำดับงาน | `02-plan/TASK-BACKLOG_SHRINE_v1.xlsx` | `02-plan/TASK-PLAN.md` |
| โครงสร้างฐานข้อมูล | `../Database/shrinedb.xlsx` | ช่อง FIELD DB / DATA TYPE ในเอกสาร API |

> **กฎการแก้เอกสาร** : แก้ที่ไฟล์ "แหล่งความจริง" ก่อน แล้วจึงอัปเดตไฟล์ที่ generate ตามมา
> เลข API ใช้รูปแบบ `X.X.X` · เลขหน้าจอใช้ `PS-01` … `PS-42` — ทั้งสองชุดอ้างอิงข้ามกันทุกเอกสาร

---

## ตัวเลขสำคัญ

| รายการ | จำนวน |
|---|---|
| หน้าจอ | **42** (PS-01 … PS-42) |
| API | **62** เส้น (กลุ่ม 1 = 8 · กลุ่ม 2 = 44 · กลุ่ม 3 = 10) · การพิจารณาคำขอ (`3.4.x` + `2.1.6`) ใช้ที่ระบบพิจารณาคำร้องกลาง web-approval-officer · รูปภาพ: เพิ่ม/แก้/ลบ (เดิม `2.5.2`–`2.5.4`) ย้ายไป api-image ผ่าน `@cdtlib/vuetify-scanner` · อ่านรูป `2.5.1` คืนกลับมา (gateway เรียก api-image-internal ตรง) |
| Task | **68** task · 172.5 คน-วัน · 10 sprint (~19 สัปดาห์) |
| ตารางฐานข้อมูล | 18 ตาราง · 396 คอลัมน์ |
| repo เดิม → repo ใหม่ | 5 → 3 |

---

## ข้อมูลตั้งต้นที่ใช้ (อยู่นอกโฟลเดอร์ docs)

| โฟลเดอร์ | เนื้อหา |
|---|---|
| `../Database/` | LAYOUT DATABASE (`shrinedb.xlsx` 18 ตาราง) |
| `../ApiSpec_MOI3/` | เอกสาร API ระบบเดิม 32 เส้น (2 ไฟล์) |
| `../SourceCode_MOI3/` | source code ระบบเดิม 5 repo |
| `../Example_Result/` | ตัวอย่างรูปแบบเอกสารที่ลูกค้าต้องการ (PDF 2 ฉบับ) |
| `../TEMPLATE/` | template มาตรฐานทีม (web-example · api-app · api-internal `0.8.0-template`) |
| `../Project_Plan_CRT_Rent4(...).csv` | แผนของ PM (ดูผลตรวจใน `03-analysis/PM-PLAN-CHECK.md`) |
