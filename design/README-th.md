# minimal-motion-infographic - คู่มือใช้งาน

Skill สำหรับทำ infographic, poster ตัวอักษร และ motion graphic แบบมินิมอลที่ไม่ดูเป็น AI slop
สรุปมาจากคลิป: Infographic Do's & Don'ts (14 ข้อ), 5 Typography Principles, Minimalist Motion "Compound Interest"

## โครงสร้าง
```
SKILL.md                 สั้น: fast path + anti-slop + ชี้ไปไฟล์อื่น (Claude โหลดทุกครั้ง)
references/              กฎละเอียด - เปิดอ่านเฉพาะตอนจำเป็น (ประหยัด token)
  presets.md             สเปกสี/ฟอนต์ 4 สไตล์
  infographic-rules.md   14 ข้อ
  typography-rules.md    5 ข้อ
  motion-rules.md        โครงเรื่อง, easing, การตัดต่อ, เสียง, export
  tool-recipes.md        After Effects / Figma / Remotion-GSAP / CapCut-Premiere
  case-study-system.md   ระบบเอกสาร portfolio / case study (เรียนจาก Behance)
templates/               แม่แบบ - แก้แค่บล็อก DATA
  tokens.css             ตัวแปรกลาง (สี ฟอนต์ ขนาด easing) ของทั้ง 4 สไตล์
  mono-minimal.html      ขาว-ดำ จุดเดียวกลายเป็นกราฟ
  editorial-swiss.html   ตัวอักษรยักษ์ crop ขอบ + grid
  clear-infographic.html การ์ดสถิติ + donut
  case-study.html        portfolio: บทละสีพื้น โครงเดิม เลขบทยักษ์ ป้ายแนวตั้ง โน้ตลายมือ
tools/
  new.mjs                สร้างงานใหม่จาก template + inline CSS เป็นไฟล์เดียว
  slop-lint.mjs          ตรวจ AI-slop (ฟอนต์>2, สีเยอะ, gradient ม่วง, glass, emoji, animation วน, กำแพงข้อความ)
  contact-sheet.sh       รวมเฟรมวิดีโอเป็นภาพเดียวไว้ตรวจ motion
  study-video.sh         ศึกษาคลิปอ้างอิงใหม่: contact sheet + ถอดเสียง
  transcribe.py          ตัวถอดเสียง (faster-whisper) ใช้โดย study-video.sh
examples/                งานที่ผ่านเกณฑ์ ไว้เป็นต้นแบบ
```

## ใช้งานเร็ว
```bash
node tools/new.mjs mono out/my-piece.html      # mono | swiss | clear | doc
# แก้เฉพาะ const DATA = {...} ในไฟล์
node tools/slop-lint.mjs out/my-piece.html     # FAIL ต้องแก้, WARN ให้พิจารณา
bash tools/contact-sheet.sh render.mp4 1       # ตรวจ motion จากภาพเดียว
bash tools/study-video.sh ref.mp4 study/ref    # เรียนจากคลิปใหม่
```
สั่ง Claude ได้เลย เช่น "ทำ infographic สไตล์ clear เรื่อง ... ด้วย skill minimal-motion-infographic"

## ทำไมประหยัด token
- SKILL.md สั้น กฎละเอียดแยกไว้ใน references/ ซึ่งเปิดอ่านเฉพาะตอนที่งานต้องใช้
- Template แยกเนื้อหาไว้ใน `DATA` จุดเดียว Claude จึงแก้แค่ไม่กี่บรรทัดแทนการเขียนทั้งหน้าใหม่
- slop-lint ตอบสั้นบรรทัดละปัญหา ไม่ต้องให้ Claude อ่านโค้ดทั้งไฟล์เพื่อรีวิว
- contact sheet = ภาพเดียวแทนหลายสิบเฟรม

## ต้องมี
Node 18+, ffmpeg (สำหรับวิดีโอ), uv (สำหรับถอดเสียง - ดึง Python 3.12 ให้เอง)

## ข้อยกเว้นของ slop-lint
ถ้าสไตล์ตั้งใจใช้ฟอนต์ 3 ตัวหรือ gradient (เช่นเส้น grid) ให้ใส่ comment ในไฟล์:
`<!-- slop-lint fonts=3 colors=3 allow=gradient,infinite (เหตุผล) -->` เขียนเหตุผลไว้เสมอ
