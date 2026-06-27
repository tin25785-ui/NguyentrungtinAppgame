$source = @"
using System;
using System.IO;

public class AmbientMusicGenerator {
    public static void GenerateBGM(string filename) {
        int sampleRate = 44100;
        int durationSec = 16;
        int numSamples = sampleRate * durationSec;
        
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
            
            double[] pentatonic = { 261.63, 329.63, 392.00, 440.00, 523.25 }; // C4, E4, G4, A4, C5
            
            for (int i = 0; i < numSamples; i++) {
                double t = (double)i / sampleRate;
                double val = 0;
                
                // Slow ambient pad
                val += Math.Sin(2 * Math.PI * 130.81 * t) * 0.15; // C3 drone
                val += Math.Sin(2 * Math.PI * 196.00 * t) * 0.1;  // G3 drone
                
                // Arpeggio
                double beat = t * 2.0; // 2 notes per second
                int noteIndex = (int)beat % 5;
                // Add some variation
                if (((int)(t / 4.0)) % 2 == 1) {
                    noteIndex = (4 - noteIndex);
                }
                double freq = pentatonic[noteIndex];
                
                double env = 1.0 - (beat - Math.Floor(beat)); // Decay
                env = Math.Pow(env, 2); // Soft attack/decay feel
                
                val += Math.Sin(2 * Math.PI * freq * t) * env * 0.2;
                
                // Very gentle volume
                val *= 0.6;
                
                short outVal = (short)(32767 * Math.Max(-1.0, Math.Min(1.0, val)));
                bw.Write(outVal);
            }
        }
    }
}
"@

Add-Type -TypeDefinition $source
[AmbientMusicGenerator]::GenerateBGM("assets/sounds/lobby_bgm.wav")
Write-Host "Generated lobby BGM."
