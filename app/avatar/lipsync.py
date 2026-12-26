import io,wave,array
def mouth_cues(wav_bytes,ms=50):
    """Loudness per frame, 0-9, from 16-bit WAV. Drives mouth opening; not phoneme lip sync."""
    with wave.open(io.BytesIO(wav_bytes)) as w:
        samples=array.array("h",w.readframes(w.getnframes())); step=max(1,w.getframerate()*w.getnchannels()*ms//1000)
    levels=[max(map(abs,samples[i:i+step])) for i in range(0,len(samples),step)]
    top=max(levels,default=0) or 1
    return "".join(str(round(9*x/top)) for x in levels)
