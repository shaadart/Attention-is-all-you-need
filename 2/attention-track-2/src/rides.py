v1, pc, c1, v2, xk, c2, br, bu, fc, ou = [SEC[n][0] for n in ("Verse 1", "Pre-Chorus", "Chorus 1", "Verse 2", "Crack", "Chorus 2", "Bridge", "Build", "Final Chorus", "Outro")]
curve("Ride Bus", [(0, -7), (v1, -7), (pc, -7), (c1 - .01, -2.5), (c1, -2), (v2 - .01, -2), (v2, -5.5), (xk, -5.5), (c2 - .01, -5.5), (c2, 0), (br - .01, 0), (br, -3), (bu, -11), (bu + 8, -7), (fc - .01, -1), (fc, 1.5), (ou, 1.5)])
curve("LeadVox", [(0, -3), (v1 - .01, -3), (v1, 0), (pc, 0), (c1 - .01, 1), (c1, 0), (v2 - .01, 0), (v2, -1), (c2 - .01, -1), (c2, 0), (br - .01, 0), (br, -4), (bu - .01, -4), (bu, -1), (fc - .01, 1), (fc, 1.5), (ou, 1.5)], VOL["LeadVox"])
curve("Hum", [(0, 0), (v1 - 2, 0), (v1, -13), (c1 - .01, -17), (c1, -24), (v2 - .01, -24), (v2, -14), (xk + 1.5, -9), (c2 - .01, -9), (c2, -22), (br - .01, -22), (br, -4), (bu, -4), (bu + 8, -14), (fc - .01, -20), (fc, -26), (ou, -26)], VOL["Hum"])
curve("Sarangi", [(0, 0), (br - .01, 0), (br, -6), (bu - .01, -6), (bu, 0)], VOL["Sarangi"])
