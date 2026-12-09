# manim-minimal - คู่มือ

Skill ทำแอนิเมชัน/กราฟคณิตด้วย Manim แบบมินิมอล ไม่ใช่หน้าตา Manim ค่าเริ่มต้นหรือ AI slop
ได้แนวคิด workflow (แยก class ต่อ scene, ตรวจเฟรมหลัง render) จาก Yusuke710/manim-skill (MIT) แต่ระบบภาพทำใหม่ทั้งหมด

## ต่างจากต้นฉบับยังไง
| ต้นฉบับ | ตัวนี้ |
|---|---|
| หัวข้อไล่สีฟ้า->ม่วง, ตัวหนังสือ Computer Modern | ฟอนต์เดียวทั้งข้อความและสมการ (Inter/Bahnschrift หรือ monospace) |
| สีรุ้ง BLUE/GREEN/YELLOW/PURPLE | พื้น + หมึก + เทา + accent สีเดียว |
| กล่องมุมมนมีไอคอน, สัญลักษณ์ลอยเป็นพื้นหลัง | พื้นว่าง ใช้ระยะห่างจัดกลุ่ม |
| ต้องมี LaTeX | ไม่ต้องมี: `Eq()` ใช้ Pango, `Num()` แทน DecimalNumber |
| ไม่มีตัวตรวจสไตล์ | `style_lint.py` จับสีรุ้ง, gradient, ฟอนต์ hard-code, Indicate/Flash, กล่อง |

## โครงสร้าง
```
SKILL.md              สั้น - Claude โหลดทุกครั้ง
style/mm.py           ชุดสไตล์: setup(), T(), Eq(), Axes0(), Curve(), Num(), flip(), arrive()...
templates/
  explainer.py        ธีม ink->paper (sans) เรื่อง slope ของ x² = 2x
  mono-notebook.py    ธีม mono (ฟอนต์ monospace, สีเลือกเอง) เรื่อง Fibonacci -> φ
tools/
  render.sh           lint -> render ทุก scene -> รวม video.mp4 -> sheet.jpg (15 เฟรมในภาพเดียว)
  style_lint.py       ตรวจ AI slop ในโค้ด Manim
references/           style.md, recipes.md, gotchas.md - เปิดเฉพาะตอนต้องใช้
```

## ใช้งาน
```bash
cp templates/mono-notebook.py ~/work/phi/phi.py      # คัดลอกไปที่งาน
# แก้สีบรรทัดเดียว: setup("mono", accent="#FFB000")
bash tools/render.sh ~/work/phi/phi.py               # preview 480p15
bash tools/render.sh ~/work/phi/phi.py S2_Converge   # render ใหม่เฉพาะ scene
bash tools/render.sh ~/work/phi/phi.py --final       # 1080p30
```
สั่ง Claude: "ทำ animation อธิบาย ... ด้วย skill manim-minimal ธีม mono สี accent ส้ม"

## ธีม
- `ink` พื้นดำ หมึกขาว accent ส้มแดง
- `paper` พื้นกระดาษ หมึกดำ
- `mono` ฟอนต์ monospace (JetBrains Mono -> Cascadia Mono -> Consolas ...) สีเลือกได้หมด: `setup("mono", bg=..., ink=..., mute=..., accent=...)`
- เปลี่ยนฟอนต์ธีมไหนก็ได้: `setup("paper", font="mono")` หรือ `font="Inter"`
- อยากได้ Inter / JetBrains Mono: วางไฟล์ .ttf/.otf ใน `fonts/` แล้ว setup() จะลงทะเบียนให้เอง

## ประหยัด token
- ตรวจงานจาก `sheet.jpg` ภาพเดียว แทนดูวิดีโอ/หลายเฟรม
- render ใหม่เฉพาะ scene ที่แก้
- lint ตอบสั้น และรันก่อน render ทุกครั้ง จึงไม่เสีย render รอบที่ผิดสไตล์
- progress bar ของ Manim ถูกปิด

## ต้องมี
uv (ดึง Python 3.12 + manim ให้เอง), ffmpeg. LaTeX ไม่จำเป็น
