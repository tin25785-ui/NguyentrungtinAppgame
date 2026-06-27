import wave, struct, math

def make_tap(filename):
    sample_rate = 44100
    duration = 0.05
    with wave.open(filename, 'w') as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        for i in range(int(sample_rate * duration)):
            t = i / sample_rate
            # 150 Hz sine wave, exponentially decaying envelope
            envelope = math.exp(-t * 80)
            val = int(envelope * math.sin(2 * math.pi * 300 * t) * 32767 * 0.4)
            wav.writeframesraw(struct.pack('<h', val))

make_tap('assets/sounds/tap.wav')
