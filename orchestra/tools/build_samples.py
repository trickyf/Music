import subprocess, re, os, json, glob, collections, sys
import numpy as np
SRC = os.environ.get("VSCO_DIR", "vsco")  # a checkout of github.com/sgossner/VSCO-2-CE
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "samples")
PC = {"C":0,"D":2,"E":4,"F":5,"G":7,"A":9,"B":11}
# (set, articulation, folder, filename filter regex, max seconds, pitched)
SETS = [
 ("fl","sus","Woodwinds/Flute/susvib",r"_1\.wav$",9,True),
 ("fl","stac","Woodwinds/Flute/stac",r"_v2_rr1",1.5,True),
 ("picc","sus","Woodwinds/Piccolo/Sus",r"",8,True),
 ("picc","stac","Woodwinds/Piccolo/Stac",r"",1.5,True),
 ("ob","sus","Woodwinds/Oboe/Vib",r"_v3_",8,True),
 ("ob","stac","Woodwinds/Oboe/Stacc",r"_v2_rr1",1.5,True),
 ("cl","sus","Woodwinds/Clarinet/susLong",r"_v2_rr1",9,True),
 ("cl","stac","Woodwinds/Clarinet/stac",r"_v2_rr1",1.5,True),
 ("bsn","sus","Woodwinds/Bassoon/sus",r"_v2_1",9,True),
 ("bsn","stac","Woodwinds/Bassoon/stac",r"_v2_rr1",1.5,True),
 ("hn","sus","Brass/F Horn/sus",r"_v2_1",9,True),
 ("hn","stac","Brass/F Horn/stac",r"_v2_rr1",1.5,True),
 ("tpt","sus","Brass/Trumpet/sus",r"_v3_rr1",9,True),
 ("tpt","stac","Brass/Trumpet/stac",r"_v2_rr1",1.5,True),
 ("tbn","sus","Brass/Tenor Trombone/sus",r"_v2_1",9,True),
 ("tbn","stac","Brass/Tenor Trombone/stac",r"_v2_rr1",1.5,True),
 ("tba","sus","Brass/Tuba/sus",r"_v2_rr1",9,True),
 ("tba","stac","Brass/Tuba/stac",r"_v2_rr1",1.5,True),
 ("hp","sus","Strings/Harp",r"",6,True),
 ("glk","sus","Percussion/Glock",r"",4,True),
 ("xyl","sus","Percussion/Xylo",r"",2.5,True),
 ("vn","sus","Strings/Violin Section/susVib",r"_v2\.wav",10,True),
 ("vn","pizz","Strings/Violin Section/Pizz",r"_v2_rr1",2.5,True),
 ("vn","trem","Strings/Violin Section/Trem",r"_v2\.wav",8,True),
 ("va","sus","Strings/Viola Section/susvib",r"_v2_1",10,True),
 ("va","pizz","Strings/Viola Section/pizz",r"_v2_rr1",2.5,True),
 ("va","trem","Strings/Viola Section/trem",r"_v2_rr1",8,True),
 ("vc","sus","Strings/Cello Section/susvib",r"_v3_1",10,True),
 ("vc","pizz","Strings/Cello Section/pizzT",r"_v2_RR1",2.5,True),
 ("vc","trem","Strings/Cello Section/trem",r"_v2_1",8,True),
 ("cb","sus","Strings/Solo Contrabass/SusVib",r"_v3_rr1",10,True),
 ("cb","pizz","Strings/Solo Contrabass/Pizz",r"_v1_rr1",2.5,True),
]
TIMP_PITCH = [37, 40, 42, 47, 52]
TIMP = [("timp","sus","Percussion/Timpani",r"_Hit_v3_rr1",6),("timp","trem","Percussion/Timpani/Rolls",r"_Roll_v3_rr1",8)]
UNPITCHED = {  # set: {articulation: file}
 "bd": {"sus":"VSCO 1 Percussion/drums/bass/bdrum_f_1.wav","trem":"VSCO 1 Percussion/drums/bass/bdrum_roll_long1.wav"},
 "cym":{"sus":"VSCO 1 Percussion/varMetal/Cymbals/clash/crash_hit_ff_loose.wav","stac":"VSCO 1 Percussion/varMetal/Cymbals/clash/crash_hit_ff_verytight.wav","trem":"VSCO 1 Percussion/varMetal/Cymbals/susp/susp_hit_softmall_roll2_cresc.wav"},
 "sn": {"sus":"VSCO 1 Percussion/drums/snare/drum1/snare1_f_1.wav","soft":"VSCO 1 Percussion/drums/snare/drum1/snare1_mp_1.wav"},
 "tri":{"sus":"VSCO 1 Percussion/varMetal/triangle/1/triangle1_hit_mp.wav","trem":"VSCO 1 Percussion/varMetal/triangle/1/triangle1_roll.wav"},
}
def mono(f):
    r = subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","22050","-f","f32le","-"],capture_output=True)
    return np.frombuffer(r.stdout,dtype=np.float32)
def pitch(x, lo=35, hi=2400, short=False):
    sr=22050
    if len(x)<4096: return None
    pk=int(np.argmax(np.abs(x[:sr*2])))
    a = pk+int(0.04*sr) if short else min(int(0.6*sr), len(x)//3)
    seg=x[a:a+16384]
    if len(seg)<4096: seg=x[-16384:]
    seg=(seg-seg.mean())*np.hanning(len(seg))
    n=1<<18; sp=np.abs(np.fft.rfft(seg,n)); f=np.fft.rfftfreq(n,1/sr)
    h=sp.copy()
    for k in (2,3):
        d=sp[::k]; h[:len(d)]*=d; h[len(d):]=0
    m=(f>lo)&(f<hi); fr=f[m][np.argmax(h[m])]
    return 69+12*np.log2(fr/440)
def encode(src, dst, maxs, br="80k"):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    trim="silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.005"
    vd=subprocess.run(["ffmpeg","-v","info","-i",src,"-af",trim+",volumedetect","-f","null","-"],capture_output=True,text=True).stderr
    mm=re.search(r"max_volume: (-?[\d.]+) dB",vd)
    if not mm: print("SKIP (silent/unreadable)", src); return None
    peak=float(mm[1])
    fade=f"afade=t=out:st={max(0.1,maxs-0.6)}:d=0.6"
    subprocess.run(["ffmpeg","-v","error","-y","-i",src,"-ac","1","-t",str(maxs+0.05),"-af",f"{trim},volume={-3-peak}dB,afade=t=in:d=0.004,{fade}","-b:a",br,dst],check=True)
    return peak
manifest = collections.defaultdict(dict); report=[]
for s, art, folder, flt, maxs, _ in SETS:
    allf=sorted(glob.glob(os.path.join(SRC,folder,"*.wav")))
    files=[f for f in allf if re.search(flt, os.path.basename(f))] + [f for f in allf if not re.search(flt, os.path.basename(f))]
    named=[]
    for f in files:
        m=re.search(r"_([A-G])(#?)(-?\d)_", os.path.basename(f).replace(".wav","_"))
        if not m: continue
        midi=12*(int(m[3])+1)+PC[m[1]]+(1 if m[2] else 0)
        det=pitch(mono(f), short=art in("stac","pizz") or s in("hp","glk","xyl"))
        named.append((f,midi,det))
    offs=collections.Counter(round((d-n)/12) for _,n,d in named if d is not None)
    off=offs.most_common(1)[0][0]*12
    bym={}
    for f,n,d in named: bym.setdefault(n+off,f)   # first file for each pitch
    notes=[]
    for midi,f in sorted(bym.items()):
        if encode(f, f"{OUT}/{s}/{art}-{midi}.mp3", maxs) is not None: notes.append(midi)
    manifest[s][art]=notes
    report.append(f"{s}/{art}: octave fix {off:+d}, votes {dict(offs)}, notes {notes}")
for s, art, folder, flt, maxs in TIMP:
    files=[f for f in sorted(glob.glob(os.path.join(SRC,folder,"*.wav"))) if re.search(flt, os.path.basename(f))]
    notes=[]
    for i,f in enumerate(files):
        midi=TIMP_PITCH[i]  # drums 1-5, measured from their sustained rolls
        if encode(f, f"{OUT}/{s}/{art}-{midi}.mp3", maxs) is not None: notes.append(midi)
    manifest[s][art]=sorted(notes); report.append(f"{s}/{art}: detected {sorted(notes)}")
for s, arts in UNPITCHED.items():
    for art,f in arts.items():
        encode(os.path.join(SRC,f), f"{OUT}/{s}/{art}-0.mp3", 7 if art!="trem" else 9); manifest[s][art]=[0]
json.dump(manifest, open(f"{OUT}/manifest.json","w"), separators=(",",":"))
print("\n".join(report))
