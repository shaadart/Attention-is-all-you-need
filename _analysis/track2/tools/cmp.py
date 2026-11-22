import sys, os, glob
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "track1", "tools")))
from smf import read
bp="2/Track2_Blueprint/midi"; ss="2/Track2_Ardour/interchange/Track2_Ardour/midifiles"
pairs=[("01_Drums.mid",["01_Drums_A.mid","01b_Drums_B_from_bar29.mid"]),("02_Bass.mid",["02_Bass.mid"]),("03_Rhodes.mid",["03_Rhodes.mid"]),("04_ChipArp.mid",["04_Chip_Arp.mid"]),("05_Pad.mid",["05_Pad.mid"]),("06_MutedGuitar.mid",["06_Muted_Guitar.mid"]),("07_Vocal_Melody_guide.mid",["07_Vocal_Melody_GUIDE.mid"]),("07b_Vocal_Melody_ALT_guide.mid",["07b_Vocal_Melody_ALT_GUIDE.mid"]),("08_RobotChoir.mid",["08_Robot_Choir.mid"]),("09_Crowd_trigger.mid",["09_Crowd_trigger.mid"]),("10_GameFX_trigger.mid",["10_Game_FX.mid"]),("11_LeadSynth.mid",["11_LeadSynth.mid","11_Lead_Synth.mid"]),("12_Sitar_floors.mid",["12_Sitar.mid"]),("13_ToyPiano_Dexed_mirror.mid",["13_Toy_Piano.mid"]),("14_MusicBox_seed.mid",["14_Music_Box.mid"]),("15_KeyClicks_trigger.mid",["15_Key_Clicks_trigger.mid"])]
def load(p):
    if not os.path.exists(p): return None
    div,notes,meta,progs,ccs=read(p)
    return sorted((round(s/div,3),round(d/div,3),pch,v) for s,d,pch,v,ch in notes), div
for b,sl in pairs:
    B=load(os.path.join(bp,b))
    for s in sl:
        Sx=load(os.path.join(ss,s))
        if not B or not Sx: continue
        bn=set(B[0]); sn=set(Sx[0])
        print("%-30s bp n=%d(div %d) | %-28s n=%d | common %d onlyBP %d onlySess %d" % (b,len(bn),B[1],s,len(sn),len(bn&sn),len(bn-sn),len(sn-bn)))
        d=sorted(sn-bn)[:6]
        if d: print("     sess-only sample:",d)
