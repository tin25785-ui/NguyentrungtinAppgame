# 🎰 HOÀNG GIA CASINO - TỔNG HỢP GAME BÀI ĐỈNH CAO 🃏

Chào mừng bạn đến với **Hoàng Gia Casino** - Vũ trụ game bài dân gian Việt Nam được xây dựng hoàn toàn bằng **Python & Pygame**. Dự án này được tạo ra với mục tiêu mang lại trải nghiệm Casino sang trọng, mượt mà và thông minh nhất ngay trên máy tính của bạn!

---

## 🌟 CÁC DỰ ÁN TRONG TỔNG HỢP NÀY

### 1. TIẾN LÊN MIỀN NAM ♠️♥️♣️♦️
Tựa game bài quốc dân được tái hiện với phong cách eSports chuyên nghiệp.
* **Luật chơi chuẩn chỉ**: Chặt heo, tới trắng, sảnh rồng, 3/4 đôi thông, tứ quý chặt heo...
* **AI Bot Thông minh (2 Độ khó)**: 
  * **Dễ**: Đánh bài cơ bản, thân thiện với người mới.
  * **Khó**: Biết gài hàng, giữ Heo, bắt tẩy và ra bài cực kỳ chiến thuật.
* **Hệ thống phạt điểm/cóp tiền**: Tính toán tiền phạt chặt Heo, thối Heo, Cóng (chết ngợp) chuẩn ZingPlay.
* **Chế độ chơi đa dạng**: Hỗ trợ chơi 4 người (Truyền thống) hoặc Solo 1vs1 (Hồi hộp, chớp nhoáng).

### 2. XÌ DÁCH CASINO 🃏
Không khí sòng bài Las Vegas ngập tràn trong từng ván bài Xì Dách.
* **Luật chơi khắt khe & Hấp dẫn**: Rút bài (Hit), Dằn bài (Stand), tự động nhận diện Quắc, Ngũ Linh, Xì Dách, Xì Bàng.
* **Dealer (Nhà Cái) Tự động**: Biết tính toán xác suất để quyết định rút thêm hay dằn bài ở mốc 15-16 điểm.
* **UI/UX Sang trọng**: Sảnh chờ hoàng gia với biển hiệu Neon lấp lánh, hiệu ứng hạt bụi vàng (Particle System) rơi quanh logo.
* **Hiệu ứng làm tối bài**: Người chơi nào đã "chốt" (Dằn bài hoặc Quắc) sẽ được phủ một lớp bóng đen mờ để dễ dàng quan sát tiến trình ván đấu.

---

## ✨ CÁC TÍNH NĂNG NỔI BẬT CHUNG

🎨 **Giao diện & Đồ họa (UI/UX)**
* **Hệ thống Animation Mượt mà**: Lá bài bay từ bộ bài (Deck) chia đến từng người chơi, lật bài, ném Emote (cà chua, hoa hồng).
* **Bảng Vàng (Leaderboard)**: Lưu trữ và xếp hạng tự động số tiền ($) của bạn cùng các Bot qua từng ván đấu.
* **Hồ sơ Cá nhân**: Tự do đổi tên người chơi, lưu trữ tự động vào file `player_data.json` và `scores.json`.

🎵 **Âm thanh (Sound Effects)**
* Hệ thống âm thanh chia bài sột soạt, tiếng nhạc nền Casino nhẹ nhàng.
* Tự động phát âm thanh khi Thắng (Win), Thua (Lose) hoặc khi tương tác với các nút bấm.
* Có thể bật/tắt toàn bộ âm thanh chỉ với một cú click chuột.

---

## 🚀 HƯỚNG DẪN CÀI ĐẶT & CHƠI GAME

**1. Yêu cầu hệ thống:**
* Cài đặt **Python 3.x**
* Cài đặt thư viện **Pygame**:
  ```bash
  pip install pygame
  ```

**2. Khởi động Game:**
Mở Terminal/Command Prompt tại thư mục gốc của dự án và chạy file `main.py`:
```bash
python main.py
```

**3. Điều hướng:**
* Sau khi chạy `main.py`, bạn sẽ được đưa vào **Sảnh Chính**.
* Tại đây, bạn có thể chọn tựa game mình muốn chơi: **Tiến Lên** hoặc **Xì Dách**.

---

## 🛠️ CẤU TRÚC THƯ MỤC
* `main.py`: Sảnh trung tâm, nơi liên kết tất cả các minigame.
* `tienlen/`: Chứa toàn bộ source code của game Tiến Lên Miền Nam.
* `xidach/`: Chứa toàn bộ source code của game Xì Dách.
* `common/`: Bộ thư viện dùng chung cho mọi game (Animation, UI Buttons, Render bài, Save/Load dữ liệu, System Rules).
* `assets/`: Nơi lưu trữ hình ảnh (Lá bài, Avatar, Background) và âm thanh.
* `scores.json` / `player_data.json`: File cơ sở dữ liệu lưu tên và tiền của người chơi.

---
*Dự án được hoàn thiện bằng sự nhiệt huyết và niềm đam mê với các tựa game bài truyền thống! Chúc các bạn chơi game vui vẻ!* 🎊
