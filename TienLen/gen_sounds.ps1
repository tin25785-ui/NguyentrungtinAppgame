$source = @"
using System;
using System.IO;

public class SoundGenerator {
    public static void GenerateWav(string filename, int freqStart, int freqEnd, int durationMs, string type) {
        int sampleRate = 44100;
        int numSamples = sampleRate * durationMs / 1000;
        using (FileStream fs = new FileStream(filename, FileMode.Create))
        using (BinaryWriter bw = new BinaryWriter(fs)) {
            bw.Write(new char[4] { 'R', 'I', 'F', 'F' });
            bw.Write(36 + numSamples * 2);
            bw.Write(new char[8] { 'W', 'A', 'V', 'E', 'f', 'm', 't', ' ' });
            bw.Write(16);
            bw.Write((short)1);
            bw.Write((short)1);
            bw.Write(sampleRate);
            bw.Write(sampleRate * 2);
            bw.Write((short)2);
            bw.Write((short)16);
            bw.Write(new char[4] { 'd', 'a', 't', 'a' });
            bw.Write(numSamples * 2);
            for (int i = 0; i < numSamples; i++) {
                double t = (double)i / sampleRate;
                double progress = (double)i / numSamples;
                double freq = freqStart + (freqEnd - freqStart) * progress;
                
                double fade = 1.0;
                if (progress > 0.8) fade = (1.0 - progress) / 0.2;
                
                short val = (short)(16000 * Math.Sin(2 * Math.PI * freq * t) * fade);
                
                if (type == "noise") {
                    Random rand = new Random();
                    val = (short)(rand.Next(-10000, 10000) * fade);
                }
                
                bw.Write(val);
            }
        }
    }
}
"@

Add-Type -TypeDefinition $source

New-Item -ItemType Directory -Force -Path "assets/sounds" | Out-Null

[SoundGenerator]::GenerateWav("assets/sounds/play.wav", 800, 600, 100, "tone")
[SoundGenerator]::GenerateWav("assets/sounds/deal.wav", 1200, 1200, 50, "tone")
[SoundGenerator]::GenerateWav("assets/sounds/skip.wav", 200, 150, 150, "tone")
[SoundGenerator]::GenerateWav("assets/sounds/win.wav", 400, 800, 500, "tone")
[SoundGenerator]::GenerateWav("assets/sounds/lose.wav", 300, 150, 500, "tone")

Write-Host "Generated sound files successfully."
