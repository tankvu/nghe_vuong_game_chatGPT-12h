# Thay đổi - Cân bằng chỉ số, Nhân vật Sinh Viên Kiến Trúc & Rigged Rendering

- **Cân bằng chỉ số (`config.py`, `characters.py`):**
  - Đặt `BOSS_MAX_HP = 5000` và bổ sung các hằng số chuyển pha: `PHASE_2_THRESHOLD = 2500`, `STUN_DURATION = 4.0`, `MAX_HEAL_PHASE_2 = 1000`, `HEAL_REDUCE_PER_HIT = 50`.
  - Cập nhật chỉ số **Họa Sĩ Mực**: `HP: 450`, `Normal: 45`, `Heavy: 110`, `Ulti: 450`.
  - Mở khóa nhân vật thứ 2 **Sinh Viên Kiến Trúc** (`HP: 700`, `Normal: 30`, `Heavy: 75`, `Ulti: 320`) với bảng màu riêng và bộ kỹ năng hình học (`ruler`, `compass`, `building`).
- **Hệ thống vẽ khối khớp nối & HUD (`renderer.py`):**
  - Xây dựng hệ thống Rigged Stickman / khối hình học khớp nối (Head, Torso, Shoulders, Elbows, Hands, Hips, Legs) cho cả Nhân vật và Boss.
  - Boss có tư thế rõ ràng: giơ 1 tay (`punch`), giơ cả 2 tay phát sáng đỏ (`slam`), quét ngang 1 tay (`sweep`), và gục đầu kèm sao xoay khi choáng chuyển pha 4s.
  - Nhân vật có tư thế cúi người (`DUCK`), chéo tay (`GUARD`), vung cả 2 tay (`HEAVY`).
  - Hiệu ứng chiêu thức hình học cho **Sinh Viên Kiến Trúc**: phóng thước kẻ (`ruler`), phóng tam giác/compa (`compass`), và thả khối tòa nhà có lưới cửa sổ từ đỉnh màn hình xuống đầu Boss (`building`).
  - Bổ sung HUD hỗ trợ chiến đấu: thanh chuỗi combo Ulti `[1. Clap] -> [2. Raise High] -> [3. Slam Down]` và thanh đếm ngược choáng chuyển pha 4.0s kèm bộ đếm combo giảm hồi máu.
- **Màn hình chọn chiến binh & Vòng lặp chính (`screens.py`, `main.py`):**
  - Mở chọn **Sinh Viên Kiến Trúc** trên màn hình chọn chiến binh và hiển thị đầy đủ chỉ số HP / Normal / Heavy / Ulti ở bảng bên phải.
  - Kết nối các cờ trạng thái mới (`duck`, `guard`/`block`, `heavy`/`heavies`, `ulti_step`) từ `tracker.py` sang `battle.py` trong `main.py` (kèm phím tắt `S`/`Down` cúi người, `L` đánh mạnh).

# Thay đổi - Nâng cấp tracking người chơi

- Thêm One Euro Filter thích ứng cho tọa độ x/y/z của 33 landmark để giảm rung nhưng bám cử chỉ nhanh.
- Theo dõi từng chân độc lập: cổ chân ưu tiên, đầu gối dự phòng theo từng bên khi một cổ chân bị khuất; tránh tính tốc độ qua các frame đổi loại khớp.
- Giảm báo di chuyển giả do thân trên lắc khi landmark hai chân vẫn rõ.
- Thêm deadzone và làm mượt nhẹ tín hiệu di chuyển ngang.
- Tách luồng capture webcam khỏi luồng inference; bộ đệm một frame luôn ưu tiên ảnh mới nhất để tránh tích lũy độ trễ.
- Đặt cấu hình camera 640×480 / mục tiêu 30 FPS, giảm số worker OpenCV và chỉ định MediaPipe Tasks chạy CPU.
- Giữ tương thích với backend MediaPipe Solutions và Tasks; giữ nguyên thao tác đánh, thủ, né, Ulti và gameplay.
- Thêm bài kiểm tra tracking mô phỏng không cần webcam.
