# แบบหน้าจอใน Figma — ระบบทะเบียนศาลเจ้า (PS-01 … PS-42)

> 🔗 [เปิดไฟล์ Figma ทั้งหมด](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/) · หรือดับเบิลคลิก `เปิด Figma - ภาพหน้าจอทั้งหมด (Screens).webloc` ในโฟลเดอร์นี้
> ภาพหน้าจอทุกหน้าก็แนบไว้ใน `Program-Spec_SHRINE_v1.docx` ให้ดูได้โดยตรงแล้วเช่นกัน (ไม่ต้องเปิด Figma ถ้าแค่จะดูภาพ)
> อัปเดตล่าสุด: 2026-08-25 · เจ้าของไฟล์ออกแบบ: ทีม SA (Pleum)

---

## ไฟล์ออกแบบ

| รายการ | ค่า |
|---|---|
| ชื่อไฟล์ Figma | ระบบทะเบียนศาลเจ้า — Screens (PS-01…PS-42) |
| หน้า (Page) | `Screens` |
| ลิงก์ไฟล์ | [https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/) |
| จำนวนเฟรม | 42 เฟรม (PS-01 … PS-42) |
| ขนาดเฟรม | กว้าง 1440 px · สูงตามเนื้อหา (Auto layout) |
| ฟอนต์ | Bai Jamjuree |
| สีหลัก | `#5E35B1` (ตาม `TEMPLATE/web-example`) |

---

## กติกาการใช้งาน

1. **Figma = ต้นฉบับที่แก้ไขได้ของภาพหน้าจอ** · `Program-Spec_SHRINE_v1.docx` = แหล่งความจริงของ Element / Button / Exit criteria (และแนบภาพจาก Figma ไว้ให้ดูสะดวกด้วย)
2. ทีม Frontend/UX ปรับการจัดวางในเฟรมได้ แต่ **ห้ามเพิ่ม/ลดจำนวนเฟรม** — ต้องคงไว้ 42 เฟรมตามที่ลูกค้ากำหนด
3. ถ้าปรับ Element หรือ Button ในเฟรม ต้องแก้ `Program-Spec_SHRINE_v1.docx` (ทั้งตารางข้อมูลและภาพที่แนบ) ให้ตรงกันด้วย
4. ชื่อเฟรมใช้รูปแบบ `PS-xx  ชื่อหน้าจอ` — อย่าเปลี่ยนรหัส `PS-xx` เพราะทุกเอกสารอ้างอิงถึง
5. เฟรมสร้างด้วย Auto layout ทั้งหมด · ใช้สี/ฟอนต์/ระยะห่างเดียวกับ `TEMPLATE/web-example`

---

## รายการเฟรมทั้ง 42 หน้าจอ

| PS ID | ชื่อหน้าจอ | ระบบงาน | หน้าจอเดิม (MOI3) | เปิดใน Figma |
|---|---|---|---|---|
| `PS-01` | หน้าจอเริ่มต้น และค้นหารายการคำขอทะเบียนศาลเจ้า | ระบบคำขอทะเบียนศาลเจ้า (GEN-SHRINEREQ) | Home.vue + GetDocument.vue (dialog) | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=3-2&m=dev) |
| `PS-02` | รายการคำขอทะเบียนศาลเจ้า / รายการที่รอบันทึกผลพิจารณา | ระบบคำขอทะเบียนศาลเจ้า (GEN-SHRINEREQ) | ListsDocument.vue | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=3-65&m=dev) |
| `PS-03` | คำขอทะเบียนศาลเจ้า (หน้าจอรวม 4 แท็บ) | ระบบคำขอทะเบียนศาลเจ้า (GEN-SHRINEREQ) | Shrine.vue + dialog พิมพ์ + dialog จำหน่าย | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=3-163&m=dev) |
| `PS-04` | ผู้ยื่นคำขอ (แท็บที่ 1) | ระบบคำขอทะเบียนศาลเจ้า (GEN-SHRINEREQ) | Requestor1.vue + ReadSMCard.vue (dialog) | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=3-232&m=dev) |
| `PS-05` | รายละเอียดศาลเจ้า (แท็บที่ 2) | ระบบคำขอทะเบียนศาลเจ้า (GEN-SHRINEREQ) | Requestor2.vue | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=3-398&m=dev) |
| `PS-06` | ความประสงค์ดำเนินการ (แท็บที่ 3) | ระบบคำขอทะเบียนศาลเจ้า (GEN-SHRINEREQ) | Requestor3.vue | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=3-511&m=dev) |
| `PS-07` | รายละเอียดศาลเจ้า (กรณีขอตั้งศาลเจ้า) | ระบบคำขอทะเบียนศาลเจ้า (GEN-SHRINEREQ) | Process1.vue | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=4-2&m=dev) |
| `PS-08` | ประวัติความเป็นมา (กรณีขอตั้งศาลเจ้า) | ระบบคำขอทะเบียนศาลเจ้า (GEN-SHRINEREQ) | Requestor3.vue (ส่วน inline — ไม่มีไฟล์แยก) | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=4-141&m=dev) |
| `PS-09` | ข้อมูลทรัพย์สิน / ขออุทิศที่ดิน อาคาร | ระบบคำขอทะเบียนศาลเจ้า (GEN-SHRINEREQ) | Process2.vue | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=4-176&m=dev) |
| `PS-10` | ข้อมูลผู้จัดการปกครอง/ผู้ตรวจตราสอดส่อง / ขอแต่งตั้งผู้จัดการศาลเจ้า | ระบบคำขอทะเบียนศาลเจ้า (GEN-SHRINEREQ) | Process3.vue | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=4-319&m=dev) |
| `PS-11` | ขอถอดถอนผู้จัดการศาลเจ้า | ระบบคำขอทะเบียนศาลเจ้า (GEN-SHRINEREQ) | Process4.vue | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=4-435&m=dev) |
| `PS-12` | ขอทำสัญญาเช่า | ระบบคำขอทะเบียนศาลเจ้า (GEN-SHRINEREQ) | Process5.vue | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=4-488&m=dev) |
| `PS-13` | ขอเบิกจ่าย | ระบบคำขอทะเบียนศาลเจ้า (GEN-SHRINEREQ) | Process6.vue | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=4-545&m=dev) |
| `PS-14` | สำหรับเจ้าหน้าที่ (แท็บที่ 4) | ระบบคำขอทะเบียนศาลเจ้า (GEN-SHRINEREQ) | Requestor4.vue | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=4-599&m=dev) |
| `PS-15` | หน้าจอเริ่มต้นระบบจัดการข้อมูลศาลเจ้า | ระบบจัดการข้อมูลศาลเจ้า (GEN-CHECK-SHRINE) | Home.vue | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=4-719&m=dev) |
| `PS-16` | ค้นหา/แก้ไขข้อมูลทะเบียนศาลเจ้า | ระบบจัดการข้อมูลศาลเจ้า (GEN-CHECK-SHRINE) | searchAndEdit.vue | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=4-753&m=dev) |
| `PS-17` | ตาราง (ผลการค้นหาศาลเจ้า) | ระบบจัดการข้อมูลศาลเจ้า (GEN-CHECK-SHRINE) | TabTableSearchAndEdit.vue | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=4-830&m=dev) |
| `PS-18` | แก้ไขข้อมูล (เลขทะเบียนศาลเจ้า / ยอดเงินยกมา) | ระบบจัดการข้อมูลศาลเจ้า (GEN-CHECK-SHRINE) | TabEditShrineIdAndMoney.vue | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=4-926&m=dev) |
| `PS-19` | หน้าจอรวมข้อมูลศาลเจ้า (6 แท็บ) | ระบบจัดการข้อมูลศาลเจ้า (GEN-CHECK-SHRINE) | createData.vue | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=5-2&m=dev) |
| `PS-20` | ข้อมูลศาลเจ้า (แท็บที่ 1) | ระบบจัดการข้อมูลศาลเจ้า (GEN-CHECK-SHRINE) | TabAddShrine.vue | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=5-63&m=dev) |
| `PS-21` | ข้อมูลศาลเจ้า (รายละเอียด) | ระบบจัดการข้อมูลศาลเจ้า (GEN-CHECK-SHRINE) | SubTabDataShrine.vue | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=5-147&m=dev) |
| `PS-22` | ประวัติความเป็นมา (ศาลเจ้า) | ระบบจัดการข้อมูลศาลเจ้า (GEN-CHECK-SHRINE) | SubTabHistory.vue | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=5-288&m=dev) |
| `PS-23` | ผู้จัดการปกครอง/ผู้ตรวจตราสอดส่อง (แท็บที่ 2) | ระบบจัดการข้อมูลศาลเจ้า (GEN-CHECK-SHRINE) | TabAddOfficer.vue | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=5-319&m=dev) |
| `PS-24` | รายชื่อผู้จัดการปกครองทั้งหมด | ระบบจัดการข้อมูลศาลเจ้า (GEN-CHECK-SHRINE) | SubTableOfficer.vue | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=5-374&m=dev) |
| `PS-25` | รายละเอียดผู้จัดการปกครอง/ผู้ตรวจตราสอดส่อง | ระบบจัดการข้อมูลศาลเจ้า (GEN-CHECK-SHRINE) | SubTabDataOfficer.vue | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=5-471&m=dev) |
| `PS-26` | ข้อมูลทรัพย์สิน (แท็บที่ 3) | ระบบจัดการข้อมูลศาลเจ้า (GEN-CHECK-SHRINE) | TabAsset.vue | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=5-641&m=dev) |
| `PS-27` | รายการทรัพย์สินทั้งหมด | ระบบจัดการข้อมูลศาลเจ้า (GEN-CHECK-SHRINE) | SubTableAsset.vue + dialog แสดงรูปทรัพย์สิน | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=5-696&m=dev) |
| `PS-28` | รายละเอียดทรัพย์สิน | ระบบจัดการข้อมูลศาลเจ้า (GEN-CHECK-SHRINE) | SubTabDataAsset.vue | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=5-809&m=dev) |
| `PS-29` | ข้อมูลการเช่าทรัพย์สิน (แท็บที่ 4) | ระบบจัดการข้อมูลศาลเจ้า (GEN-CHECK-SHRINE) | TabRental.vue | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=5-973&m=dev) |
| `PS-30` | รายการเช่าทั้งหมด | ระบบจัดการข้อมูลศาลเจ้า (GEN-CHECK-SHRINE) | SubTableRental.vue | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=5-1028&m=dev) |
| `PS-31` | รายละเอียดสัญญาเช่า | ระบบจัดการข้อมูลศาลเจ้า (GEN-CHECK-SHRINE) | SubTabDataRental.vue | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=6-2&m=dev) |
| `PS-32` | ข้อมูลรายรับ-รายจ่าย (แท็บที่ 5) | ระบบจัดการข้อมูลศาลเจ้า (GEN-CHECK-SHRINE) | TabBalance.vue | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=6-208&m=dev) |
| `PS-33` | รูปภาพศาลเจ้า (แท็บที่ 6) | ระบบจัดการข้อมูลศาลเจ้า (GEN-CHECK-SHRINE) | TabGetPicture.vue | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=6-370&m=dev) |
| `PS-34` | ตารางรหัส : วัตถุประสงค์การเช่าทรัพย์สิน | ระบบจัดการข้อมูลศาลเจ้า (GEN-CHECK-SHRINE) | tables/editTable.vue + dialog วัตถุประสงค์ | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=6-461&m=dev) |
| `PS-35` | ตารางรหัส : อัตราค่าเช่า | ระบบจัดการข้อมูลศาลเจ้า (GEN-CHECK-SHRINE) | tables/editTable2.vue + dialog อัตรา | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=6-561&m=dev) |
| `PS-36` | ตารางรหัส : ทำเล | ระบบจัดการข้อมูลศาลเจ้า (GEN-CHECK-SHRINE) | tables/editTable3.vue + dialog ทำเล | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=6-666&m=dev) |
| `PS-37` | หน้าจอเริ่มต้นระบบรายงานศาลเจ้า | ระบบรายงานศาลเจ้า (GEN-SHRINE-REPORT) | Home.vue | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=6-794&m=dev) |
| `PS-38` | รายงานสารบัญศาลเจ้า | ระบบรายงานศาลเจ้า (GEN-SHRINE-REPORT) | Shrine.vue | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=6-828&m=dev) |
| `PS-39` | รายงานทะเบียนทรัพย์สิน | ระบบรายงานศาลเจ้า (GEN-SHRINE-REPORT) | Asset.vue | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=6-927&m=dev) |
| `PS-40` | รายงานรายการส่งเก็บกรม | ระบบรายงานศาลเจ้า (GEN-SHRINE-REPORT) | Acc.vue (ระบบเดิมยังพัฒนาไม่เสร็จ) | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=6-1025&m=dev) |
| `PS-41` | รายงานบัญชีรายรับ-รายจ่าย | ระบบรายงานศาลเจ้า (GEN-SHRINE-REPORT) | AccDetail.vue (ระบบเดิมยังพัฒนาไม่เสร็จ) | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=6-1131&m=dev) |
| `PS-42` | ศาลเจ้าดีเด่น (ประกาศรางวัลประจำปี) | ระบบศาลเจ้าดีเด่น (GEN-SHRINE-REWARD) | Reward.vue | [เปิดเฟรม](https://www.figma.com/design/aoyQsr0XyCk5q6GxZTGDSC/?node-id=6-1266&m=dev) |
