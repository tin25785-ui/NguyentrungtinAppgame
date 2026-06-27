$source = @"
using System;
using System.IO;

public class RealisticSoundGenerator {
    public static void GenerateCardSnap(string filename) {
        int sampleRate = 44100;
        int durationMs = 120;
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
                
                // Exponential decay envelope
                double env = Math.Exp(-40.0 * t);
                
                // Noise burst
                double noise = (rand.NextDouble() * 2.0 - 1.0) * 0.7;
                
                // Low thud (body of the card hitting table)
                double thud = Math.Sin(2 * Math.PI * 100 * t) * 0.3;
                
                // High frequency transient (paper crispness)
                double crisp = Math.Sin(2 * Math.PI * 3000 * t) * (rand.NextDouble() * 2.0 - 1.0) * Math.Exp(-80.0 * t);
                
                double mix = (noise + thud + crisp) * env;
                short val = (short)(32000 * Math.Max(-1.0, Math.Min(1.0, mix)));
                bw.Write(val);
            }
        }
    }

    public static void GenerateCardDeal(string filename) {
        int sampleRate = 44100;
        int durationMs = 600; // 0.6 seconds total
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
                
                // Create multiple small snaps spaced by 45ms
                double val = 0;
                for (int j = 0; j < 13; j++) {
                    double t_snap = t - (j * 0.045);
                    if (t_snap >= 0 && t_snap < 0.05) {
                        double env = Math.Exp(-100.0 * t_snap);
                        double noise = (rand.NextDouble() * 2.0 - 1.0) * 0.5;
                        double swish = Math.Sin(2 * Math.PI * 1500 * t_snap) * noise;
                        val += (noise * 0.5 + swish * 0.5) * env;
                    }
                }
                
                short outVal = (short)(32000 * Math.Max(-1.0, Math.Min(1.0, val)));
                bw.Write(outVal);
            }
        }
    }
}
"@

Add-Type -TypeDefinition $source
[RealisticSoundGenerator]::GenerateCardSnap("assets/sounds/play.wav")
[RealisticSoundGenerator]::GenerateCardDeal("assets/sounds/deal.wav")
Write-Host "ZingPlay-like sounds generated."
