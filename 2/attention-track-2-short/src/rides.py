v1, c1, xk, br, bu, fc, ou = [SEC[n][0] for n in ("Verse", "Chorus", "Crack", "Bridge", "Build", "Final Chorus", "Outro")]
curve("Ride Bus", [(0, -7), (v1, -7), (v1 + 5.9, -6), (v1 + 6, -3.5), (c1 - .01, -2.5), (c1, -2), (c1 + 8, -.5), (xk + 1, -.5), (br, -3), (bu, -11), (bu + 4, -6), (fc - .01, -1), (fc, 1.5), (ou, 1.5)])
curve("LeadVox", [(0, -3), (v1 - .01, -3), (v1, 0), (c1 - .01, 1), (c1, 0), (br - .01, 0), (br, -4), (bu - .01, -4), (bu, -1), (fc - .01, 1), (fc, 1.5), (ou, 1.5)], VOL["LeadVox"])
curve("Hum", [(0, 0), (v1 - 2, 0), (v1, -13), (c1 - .01, -17), (c1, -24), (xk, -24), (xk + 1, -9), (br, -4), (bu, -4), (bu + 4, -14), (fc - .01, -20), (fc, -26), (ou, -26)], VOL["Hum"])
curve("Sarangi", [(0, 0), (br - .01, 0), (br, -6), (bu - .01, -6), (bu, 0)], VOL["Sarangi"])
