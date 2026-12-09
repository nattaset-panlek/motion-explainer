# Violet Black Hole - timeline

วิดีโออธิบายว่า look **Violet** ของ `JumpRift.shader` (`_Look = 2`) ประกอบขึ้นจากอะไรบ้าง
ทีละชิ้นจาก VFX พื้นฐาน -> รวมกัน -> ได้หลุมดำม่วง ใช้ข้อความสั้นๆ และสูตรสั้นๆ เท่านั้น

- ความยาวประมาณ **95 วินาที**, 1920x1080, 30 fps (ร่าง 854x480 15 fps ก่อน)
- สไตล์: skill `manim-minimal` ธีม `mono` (ฟอนต์ monospace, พื้นดำ) + สีจาก shader เอง
- ไม่มีเสียงพูด ใช้คำบรรยายสั้นแบบ caption + ชื่อตัวแปรจริงใน shader

---

## 1. วิเคราะห์ shader (เฉพาะทางที่ Violet ใช้)

shader คือ **ray marching**: ยิงรังสีจากกล้องผ่านแต่ละพิกเซลของ quad แล้วเดินทีละก้าว (สูงสุด 112 ก้าว) ในพื้นที่ "study space" ระหว่างทางรังสีถูกแรงโน้มถ่วงดัดให้โค้ง ถ้าตกลงหลุมก็เป็นสีดำ ถ้าผ่านจานก๊าซก็เก็บแสงสะสม ถ้าหลุดออกไปก็ไปอ่านภาพพื้นหลังที่ถูกดัดแล้ว

| # | ชิ้นส่วน | ทำอะไร | สูตร / โค้ดจริง |
|---|---|---|---|
| A | **Ray + ขอบเขตทรงกลม** | ตัดพิกเซลที่รังสีไม่ผ่านทรงกลมรัศมี `_DiskRadius + 1.85` ทิ้ง | `disc = b² - (|ro|² - R²)`; `clip(disc)` |
| B | **Event horizon** | รังสีเข้าใกล้ศูนย์กลางเกิน `rs` = ดำสนิท | `if r < rs/1.02 -> hitHorizon` / `rs = 0.64/activeScale` |
| C | **การดัดแสง (lensing)** | ทุกก้าว ทิศรังสีถูกดึงเข้าหาศูนย์กลาง | `a = -1.5/rs/L/|h|²/p / r⁵`, `h = p x d` |
| D | **ภาพพื้นหลังที่ถูกดัด + แยกสี** | ใช้ทิศที่เปลี่ยนไปเลื่อน UV ของ opaque texture; R/G/B เลื่อนต่างกัน | `uv = screenUV - (d - d₀)/0.36L` / `chroma = n̂/_ChromaticShift/|Δd|` |
| E | **Photon ring** | วงแหวนเรืองบางๆ ที่ `r ~ 1.48 rs` | `glow += e^(-18/|r - 1.48rs|/rs)/0.085/T` |
| F | **ระนาบจาน (เอียง)** | จานเอียง 0.16 rad รอบ Z และ 0.10 rad รอบ X; ตรวจเมื่อรังสีตัดระนาบ | `prevY/y <= 0 -> SampleDisk(crossing)` |
| G | **ขอบเขตจาน + ความหนา** | ในสุด `1.42 rs`, นอกสุด `_DiskRadius`; หนาขึ้นตามรัศมี | `t = (r - rᵢ)/(rₒ - rᵢ)` / `fade = e^(-2.4/(y/th)²)` |
| H | **หมุน + บิดเกลียว** | มุมขึ้นกับเวลาและรัศมี -> ด้านในหมุนเร็วกว่า เป็นเกลียว | `θ = -t/_SpinSpeed - _Swirl/(r + 0.45)` |
| I | **Noise** | ฐานของลายทั้งหมด: hash -> gradient noise -> fBm 4 ชั้น | `fbm = Σ 0.5ⁱ/noise(2.04ⁱ/R/p)` |
| J | **รัศมีที่ถูกบิด** | เส้นไม่เป็นวงกลมเป๊ะ: โค้งใหญ่ (wobble) + หยัก (jagged) | `w = r + 1.3/_Wobble/n(0.32p) + 0.5/_Jagged/n(_JaggedDetail/p)` |
| K | **เส้นหนา (bands)** | แถบกว้างไม่กี่เส้น | `broad = smoothstep(n(w/_BandCount))` |
| L | **เส้นบาง (threads)** | เส้นด้ายบางคม เกิดตรงที่ noise ~ 0 | `thread = (1 - |n(w/_ThreadCount)|/6/_ThreadWidth)²` |
| M | **มาสก์** | หักเป็นช่วงโค้ง (arcs), หนักข้างเดียว (lopsided), ขอบนอกขาด (rim tear), หมอกระหว่างเส้น (haze) | `wispy = (_Haze + broad/_BandBright + thread/_ThreadBright)/arcs/lopsided` |
| N | **Doppler beaming** | ฝั่งที่ก๊าซวิ่งเข้าหากล้องสว่างกว่า | `beam = (1 + 0.42/(tan/-v))^1.65` |
| O | **สีจากความร้อน** | heat -> ม่วงเข้ม -> ม่วงอ่อน -> ขาวอมม่วง | `heat = (1-t)/1.15 + thread/0.35 + broad/0.12 + doppler/0.22` |
| P | **Jets** | ลำแสงสองข้างตามแกนจาน (Violet ใช้แบบยาว) | `jet = e^(-9|xz|²/(0.35 + 0.2|y|))/e^(-0.2|y|)` |
| Q | **รวมภาพ** | พื้นหลังที่ถูกบัง + แสงสะสม + วงแหวน | `col = bg/T + light + ring/glow` |

สีของ Violet (sRGB จาก shader):
`#5C21D9` (0.36,0.13,0.85) ม่วงเข้ม / `#9970FF` (0.6,0.44,1.0) ม่วง / `#F5EDFF` (0.96,0.93,1.0) ขาวม่วง /
jet `#AD8CFF` (0.68,0.55,1.0) / ring `#D1BFFF` (0.82,0.75,1.0)

> ไม่ได้ใช้ใน Violet (ตัดออกจากวิดีโอ): Poster/Facets/Scope (ทาสีแบน), Ink, Quasar, ไฟส่วนของ Collapse/Ripple/EntryFlash (เป็น animation เปิด-ปิด ไม่ใช่ตัว look)

---

## 2. วิธีทำ (pipeline)

1. **`render/violet.frag`** port HLSL -> GLSL 3.3 ตามโค้ดจริงทุกบรรทัด + ตัวแปร `uStage` (bitmask) เปิด/ปิดแต่ละชิ้น A-Q เพื่อแสดงทีละขั้นด้วย shader ตัวเดียวกัน
2. **พื้นหลัง**: Unity ใช้ opaque texture ของฉาก ในวิดีโอแทนด้วยภาพดาว + grid ที่สร้างเอง (เห็นการดัดชัด)
3. **`render/render.py`** (moderngl, GPU RTX 5060, offscreen) -> เรนเดอร์ loop ของแต่ละ stage เป็น PNG / mp4 วนได้พอดี (จับจังหวะหมุนครบรอบ)
4. **Manim (`mm` mono)** วาง loop ของ shader เป็นภาพเคลื่อนไหว (frame-swap) คู่กับสูตร/แผนภาพ
5. `render.sh` -> `sheet.jpg` ตรวจ -> `--final` 1080p

---

## 3. Timeline

| เวลา | Scene | ภาพ | ข้อความ / สูตรบนจอ |
|---|---|---|---|
| 0:00-0:06 | **S0_Preview** | shader จริง เต็มจอ loop (Violet ครบทุกชิ้น) | caption: `VIOLET BLACK HOLE` / tracked: `JumpRift.shader / look 2` |
| 0:06-0:09 | **S1_Pull** | ภาพหดเป็นจุดเดียว (hook ของสไตล์) | `= ?` |
| **ภาค 1 / Space** | | | |
| 0:09-0:15 | S2_Ray | เส้นตรงหลายเส้นจากกล้อง ผ่านกรอบ quad; วงกลมขอบเขต; พิกเซลนอกวงหาย | `ray = ro + d/s` / `clip(b² - |ro|² + R²)` |
| 0:15-0:21 | S3_Horizon | stage B: จุดดำกลางภาพบนพื้นดาว | `r < rs -> 0` |
| 0:21-0:30 | S4_Bend | แผนภาพ 2D: รังสีโค้งเข้าหาศูนย์กลาง (ลูกศรแรงเล็กๆ ทุกก้าว) -> stage C+D: ดาวรอบหลุมบิดเป็นวง, ขอบแยก R/G/B | `a = -1.5 rs/|h|²/p / r⁵` / `+ chroma` |
| 0:30-0:36 | S5_Ring | stage E: วงแหวนบางเรือง | `e^(-18/|r - 1.48rs|/rs)` |
| **ภาค 2 / Disk** | | | |
| 0:36-0:42 | S6_Plane | แผนภาพจานแบนวงแหวน (rᵢ, rₒ) -> เอียง 0.16/0.10 rad -> stage F+G: จานสีเรียบหลังผ่าน lensing (เห็นจานโค้งข้ามหลุม) | `1.42rs < r < R` / `e^(-2.4(y/th)²)` |
| 0:42-0:49 | S7_Swirl | ตาราง polar เส้นตรง -> บิดเป็นเกลียวตามสูตร (animate `_Swirl` 0->2.8) | `θ = -t/spin - swirl/(r+0.45)` |
| **ภาค 3 / Gas** | | | |
| 0:49-0:55 | S8_Noise | 3 ช่อง: noise -> fBm 4 ชั้นซ้อนกันทีละชั้น | `fbm = Σ ½ⁱ/n(2ⁱp)` |
| 0:55-1:01 | S9_Warp | วงกลมสมบูรณ์ -> wobble -> jagged (เส้นเดียว แสดงการบิดรัศมี) | `w = r + wobble/n + jagged/n` |
| 1:01-1:08 | S10_Lines | `A` เส้นหนา (stage K) + `B` เส้นบาง (stage L) แยกกัน -> `A + B` | `smoothstep(n(w/k))` / `(1 - |n|/6/w)²` |
| 1:08-1:15 | S11_Mask | ภาพ A+B x arcs x lopsided x rim tear (คูณทีละตัว ตัวที่เพิ่งคูณเป็นสี accent) | `x arcs x lop x tear + haze` |
| **ภาค 4 / Light** | | | |
| 1:15-1:21 | S12_Heat | แถบสี ramp heat 0->1.35 (สามสีของ shader) แล้วใส่ลงจาน | `heat -> #5C21D9 -> #9970FF -> #F5EDFF` |
| 1:21-1:26 | S13_Doppler | ลูกศรความเร็วรอบจาน; ฝั่งเข้าหากล้องสว่างขึ้น | `(1 + 0.42/v/d)^1.65` |
| 1:26-1:31 | S14_Jets | stage P: ลำแสงสองข้างค่อยๆ ยาวขึ้น | `e^(-9|xz|²/(0.35+0.2|y|))` |
| **ภาค 5 / Sum** | | | |
| 1:31-1:40 | S15_Sum | 6 ช่องย่อ (Horizon, Lens, Ring, Disk, Gas, Jets) วิ่งเข้าหากลางทีละชิ้น ตามด้วยสูตรรวม; ภาพกลางเติมชิ้นทีละ stage จนครบ | `bg/T + light + ring/glow` |
| 1:40-1:46 | S16_End | Violet เต็มจอ loop อีกครั้ง (= S0) | `= VIOLET` / tracked `JumpRift.shader` |

ทุก scene: ภาพ shader ด้านซ้าย/กลาง (~60% เฟรม), สูตรอยู่ใต้ภาพหรือขวา, caption เดียวต่อ scene ไม่เกิน ~8 คำ

---

## 4. สไตล์

- ธีม `mono`: พื้น `#0B0A10` (ดำอมม่วงจางๆ), หมึก `#EDEAF5`, เทา `#6E6A7A`
- สีเพิ่ม (ตามที่ขอ นอกจากขาว-ดำ): accent `#9970FF` (ม่วงของ shader) สำหรับ "ชิ้นที่กำลังพูดถึง", รอง `#F5EDFF`/`#5C21D9` ใช้เฉพาะใน ramp สี; แยก R/G/B ใช้ `#FF4D6D` `#4DFFB8` `#4D8BFF` เฉพาะ scene chroma
- ฟอนต์ monospace (Cascadia Mono บนเครื่องนี้) ทั้งข้อความและสูตร
- การเปลี่ยน scene: morph ต่อเนื่อง (ภาพหดเป็นช่องเล็ก -> ช่องขยายเป็นภาพถัดไป) ไม่มี transition สำเร็จรูป
- ไม่มีกล่องมีไอคอน ไม่มี gradient ใน UI (gradient มีได้เฉพาะในภาพจาก shader)

---

## 5. ไฟล์ที่จะได้

```
videos/violet-blackhole/
  timeline.md          ← ไฟล์นี้
  render/violet.frag   GLSL port + stage mask
  render/render.py     moderngl -> loops/*.mp4 + frames/
  violet.py            Manim scenes S0-S16 (mm mono)
  video.mp4, sheet.jpg
```

## 6. คำถามก่อนเริ่ม

- ความยาว ~1:45 โอเคไหม หรืออยากสั้นกว่านี้ (เช่น ~60 วินาที รวมบางภาคเข้าด้วยกัน)
- พื้นหลังที่ถูกดัด: ใช้ภาพดาว + grid ที่สร้างเอง หรือมีภาพฉากจากเกมที่อยากใช้แทน
