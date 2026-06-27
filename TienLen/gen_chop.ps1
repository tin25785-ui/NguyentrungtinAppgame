$source = @"
using System;
using System.IO;

public class ChopSoundGenerator {
    public static void GenerateChop(string filename) {
        int sampleRate = 44100;
        int durationMs = 800; // 0.8s
        int numSamples = sampleRate * durationMs / 1000;
        Random rand = new Random();
        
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
                
                // Exponential decay envelope for the strike
                double env1 = Math.Exp(-15.0 * t);
                double env2 = Math.Exp(-5.0 * t);
                
                // White noise burst for the slash
                double noise = (rand.NextDouble() * 2.0 - 1.0) * env1;
                
                // Low frequency boom for the impact
                double boom = Math.Sin(2 * Math.PI * (100 - t*80) * t) * env2 * 1.5;
                
                // Metallic resonance
                double metal = Math.Sin(2 * Math.PI * 1500 * t) * Math.Exp(-30.0 * t) * 0.5;
                
                double mix = (noise + boom + metal) * 0.7; // Avoid clipping
                short val = (short)(32000 * Math.Max(-1.0, Math.Min(1.0, mix)));
                bw.Write(val);
            }
        }
    }
}
"@
Add-Type -TypeDefinition $source
[ChopSoundGenerator]::GenerateChop("assets/sounds/chat.wav")
Write-Host "Generated chop sound."
