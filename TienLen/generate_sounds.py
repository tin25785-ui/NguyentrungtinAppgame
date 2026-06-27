import math
import wave
import struct
import os

def generate_wav(filename, freq_seq, duration_seq, sample_rate=44100):
    with wave.open(filename, 'w') as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(sample_rate)
        
        for freq, duration in zip(freq_seq, duration_seq):
            num_samples = int(sample_rate * duration)
            for i in range(num_samples):
                # Simple sine wave
                value = int(32767.0 * math.sin(2.0 * math.pi * freq * i / sample_rate))
                # Fade out to avoid clicks
                fade = 1.0
                if i > num_samples - 1000:
                    fade = (num_samples - i) / 1000.0
                value = int(value * fade)
                data = struct.pack('<h', value)
                f.writeframesraw(data)

def generate_noise(filename, duration, sample_rate=44100):
    import random
    with wave.open(filename, 'w') as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(sample_rate)
        num_samples = int(sample_rate * duration)
        for i in range(num_samples):
            value = random.randint(-16000, 16000)
            fade = 1.0
            if i > num_samples - 500:
                fade = (num_samples - i) / 500.0
            value = int(value * fade)
            data = struct.pack('<h', value)
            f.writeframesraw(data)

os.makedirs('assets/sounds', exist_ok=True)

# 1. Tiếng đánh bài (Play card) - ngắn, dứt khoát
generate_wav('assets/sounds/play.wav', [800, 600], [0.05, 0.05])

# 2. Tiếng chia bài (Deal card) - nhẹ nhàng lặp lại (1 âm)
generate_wav('assets/sounds/deal.wav', [1200], [0.05])

# 3. Tiếng thắng (Win) - giai điệu đi lên
generate_wav('assets/sounds/win.wav', [440, 554, 659, 880], [0.15, 0.15, 0.15, 0.4])

# 4. Tiếng thua (Lose) - giai điệu đi xuống
generate_wav('assets/sounds/lose.wav', [300, 250, 200, 150], [0.2, 0.2, 0.2, 0.5])

# 5. Tiếng bỏ lượt (Skip) - trầm
generate_wav('assets/sounds/skip.wav', [200], [0.15])

print("Đã tạo xong các file âm thanh cơ bản!")
