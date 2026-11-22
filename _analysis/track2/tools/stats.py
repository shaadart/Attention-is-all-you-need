import sys, os, glob, collections
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "track1", "tools")))
from smf import read, nn
for f in sorted(glob.glob(os.path.join(sys.argv[1], '*.mid'))):
    div, notes, meta, progs, ccs = read(f)
    if not notes: print(os.path.basename(f), 'EMPTY'); continue
    g = div/4
    offs = [((n[0] + g/2) % g) - g/2 for n in notes]
    offc = collections.Counter(round(o/div, 3) for o in offs)
    vel = collections.Counter(n[3] for n in notes)
    durs = collections.Counter(round(n[1]/div, 2) for n in notes)
    print("%-34s div=%d n=%d %s-%s" % (os.path.basename(f), div, len(notes), nn(min(n[2] for n in notes)), nn(max(n[2] for n in notes))))
    print("    grid offsets(beats):", offc.most_common(6))
    print("    velocities(%d distinct):" % len(vel), sorted(vel.items())[:30])
    print("    durations:", durs.most_common(8))
    print("    cc:", sorted(set(c[2] for c in ccs)), "pitchbend/other n/a; bars %.1f-%.1f" % (notes[0][0]/div/4+1, (notes[-1][0]+notes[-1][1])/div/4+1))
