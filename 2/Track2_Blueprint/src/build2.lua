-- Build the Track 2 Ardour session: buses, tracks, instruments, FX chains, levels, pans, routing.
-- MIDI regions, audio regions, tempo map and markers are added afterwards by post.py.
local DIR = "/home/shaad/Music/Attention is all you need/2/Track2_Ardour"
local NAME = "AIAYN_Track2"
local LOG = function(m) io.stderr:write("BUILD| " .. m .. "\n") end

local s = create_session(DIR, NAME, 48000)
assert(s, "could not create session")
LOG("session created")

local LV2, VST3 = ARDOUR.PluginType.LV2, ARDOUR.PluginType.VST3
local function pinfo(cands)
  for _, c in ipairs(cands) do
    local pi = ARDOUR.LuaAPI.new_plugin_info(c[1], c[2])
    if pi then LOG("instrument " .. c[1]); return pi, c[1] end
  end
  LOG("NO instrument found among: " .. cands[1][1]); return ARDOUR.PluginInfo(), nil
end
local function fx(route, cands, pos)
  for _, c in ipairs(cands) do
    local p = ARDOUR.LuaAPI.new_plugin(s, c[1], c[2], "")
    if p then
      route:add_processor_by_index(p, pos or -1, nil, true)
      LOG("fx " .. c[1] .. " -> " .. route:name())
      return p
    end
  end
  LOG("NO fx found: " .. cands[1][1] .. " for " .. route:name()); return nil
end
local function setp(proc, pairs_)  -- set plugin params by label
  if not proc then return end
  local pi = proc:to_insert(); if pi:isnil() then return end
  local pl = pi:plugin(0)
  local n = pl:parameter_count()
  local byname = {}
  for i = 0, n - 1 do
    local ok, pd = pl:get_parameter_descriptor(i, ARDOUR.ParameterDescriptor())
    if pd and pd[2] then byname[pd[2].label] = i end
  end
  for label, v in pairs(pairs_) do
    local i = byname[label]
    if i then
      local ok = pcall(function() ARDOUR.LuaAPI.set_processor_param(proc, i, v) end)
      if not ok then LOG("  param fail " .. label) end
    else LOG("  no param '" .. label .. "' in " .. proc:name()) end
  end
end
local function bus(name)
  local l = s:new_audio_route(2, 2, ARDOUR.RouteGroup(), 1, name, ARDOUR.PresentationInfo.Flag.AudioBus, ARDOUR.PresentationInfo.max_order)
  for r in l:iter() do LOG("bus " .. r:name()); return r end
end
local function connect(src, dst)
  src:output():disconnect_all()
  for i = 0, 1 do src:output():nth(i):connect(dst:input():nth(i):name()) end
end
local function midi_track(name, inst_cands)
  local pi, used = pinfo(inst_cands)
  local l = s:new_midi_track(ARDOUR.ChanCount(ARDOUR.DataType("midi"), 1), ARDOUR.ChanCount(ARDOUR.DataType("audio"), 2), true, pi, nil, ARDOUR.RouteGroup(), 1, name, ARDOUR.PresentationInfo.max_order, ARDOUR.TrackMode.Normal, true)
  for t in l:iter() do LOG("midi track " .. t:name()); return t, used end
end
local function audio_track(name)
  local l = s:new_audio_track(2, 2, ARDOUR.RouteGroup(), 1, name, ARDOUR.PresentationInfo.max_order, ARDOUR.TrackMode.Normal, true)
  for t in l:iter() do LOG("audio track " .. t:name()); return t end
end
local function db(x) return 10 ^ (x / 20) end
local function gain(r, d) r:gain_control():set_value(db(d), PBD.GroupControlDisposition.NoGroup) end
local function pan(r, v) local c = r:pan_azimuth_control(); if c then c:set_value(v, PBD.GroupControlDisposition.NoGroup) end end

-- ---------------------------------------------------------------- Master chain (copied from Track 3)
local master = s:master_out()
local meq = fx(master, {{"ACE EQ", LV2}}, 0)
local mcomp = fx(master, {{"ACE Compressor (stereo)", LV2}, {"ACE Compressor", LV2}}, 1)
local mlim = fx(master, {{"x42-dpl - Digital Peak Limiter Stereo", LV2}, {"ACE Limiter", LV2}}, 2)

-- ---------------------------------------------------------------- Buses
local drumbus = bus("Drum Bus")
local rev = fx(drumbus, {{"Dragonfly Hall Reverb", LV2}})
local dcomp = fx(drumbus, {{"ACE Compressor (stereo)", LV2}})

local distbus = bus("Distorted Drum Bus")
fx(distbus, {{"GxAmplifier-X", LV2}})  -- Guitarix VST3 crashes headless; swap in the GUI if wanted
local dtape = fx(distbus, {{"CHOWTapeModel", LV2}, {"CHOWTapeModel", VST3}})
local ddist = fx(distbus, {{"ZynDistortion", LV2}})

local bassbus = bus("Bass Bus")
local bdist = fx(bassbus, {{"ZynDistortion", LV2}})
local beq = fx(bassbus, {{"ACE EQ", LV2}})

local instbus = bus("Instruments")
local wah = fx(instbus, {{"ZynAlienWah", LV2}})

local gtrbus = bus("Guitar Bus")
fx(gtrbus, {{"GxAmplifier-X", LV2}, {"GxAmplifier-Stereo-X", LV2}})
local grev = fx(gtrbus, {{"GxReverb-Stereo", LV2}})
fx(gtrbus, {{"CHOWTapeModel", LV2}, {"CHOWTapeModel", VST3}})

local vocbus = bus("Vocal Bus")
local vcomp = fx(vocbus, {{"ACE Compressor (stereo)", LV2}})
local veq = fx(vocbus, {{"ACE EQ", LV2}})

local crowdbus = bus("Crowd Bus")
local ceq = fx(crowdbus, {{"ACE EQ", LV2}})
local crev = fx(crowdbus, {{"Dragonfly Hall Reverb", LV2}})

-- ---------------------------------------------------------------- MIDI tracks
local T = {}
local SURGE = {{"Surge XT", LV2}, {"Surge XT", VST3}, {"ACE Reasonable Synth", LV2}}
local DRUMS_A = {{"Blonde Bop Drumkit", LV2}, {"Black Pearl Drumkit Multi", LV2}, {"Black Pearl Drumkit", LV2}, {"AVL Drumkits", LV2}, {"ACE Reasonable Synth", LV2}}
local DRUMS_B = {{"Black Pearl Drumkit Multi", LV2}, {"Black Pearl Drumkit", LV2}, {"Blonde Bop Drumkit", LV2}, {"ACE Reasonable Synth", LV2}}
local ZYN = {{"ZynAddSubFX", LV2}, SURGE[1], SURGE[3]}
local HELM = {{"Helm", LV2}, SURGE[1], SURGE[3]}
local SFZ = {{"ZynAddSubFX", LV2}, SURGE[3]}  -- sfizz VST3 crashes headless; load it in the GUI
local DEXED = {{"Dexed", VST3}, SURGE[1], SURGE[3]}
local DS = {{"DecentSampler", VST3}, SURGE[1], SURGE[3]}
local RS = {{"ACE Reasonable Synth", LV2}}

local spec = {
  {"01 Drums A (Blonde Bop)", DRUMS_A, drumbus, 0, nil},
  {"01b Drums B (Black Pearl, from bar 29)", DRUMS_B, distbus, 0, nil},
  {"02 Bass (Zyn)", ZYN, bassbus, 0, nil},
  {"03 Rhodes (Surge)", SURGE, instbus, -4, 0.6},
  {"04 Chip Arp (Surge square)", SURGE, instbus, -10, 0.5},
  {"05 Pad (Surge saw)", SURGE, instbus, -8, 0.5},
  {"06 Muted Guitar (Zyn pluck; swap to sfizz)", SFZ, gtrbus, -2, nil},
  {"07 Vocal Melody GUIDE", RS, vocbus, -6, 0.5},
  {"07b Vocal Melody ALT GUIDE", RS, vocbus, -6, 0.5},
  {"08 Robot Choir (Surge -> vocoder)", SURGE, instbus, -8, 0.5},
  {"09 Crowd trigger (replace with sampler)", RS, crowdbus, -12, nil},
  {"10 Game FX (Surge 8-bit)", SURGE, nil, -10, 0.5},
  {"11 Lead Synth (Helm)", HELM, instbus, -6, 0.75},
  {"12 Sitar (DecentSampler)", DS, nil, -8, 0.9},
  {"13 Toy Piano (Dexed)", DEXED, nil, -18, 0.95},
  {"14 Music Box (DecentSampler glock)", DS, nil, -20, 0.5},
  {"15 Key Clicks trigger (sampler)", RS, nil, -14, 0.1},
}
local used = {}
for _, sp in ipairs(spec) do
  local t, u = midi_track(sp[1], sp[2])
  T[sp[1]] = t; used[sp[1]] = u or "none"
  if sp[3] then connect(t, sp[3]) end
end
-- guitar track: Track 3's ACE Delay (dotted, synced) for the chank hits
local gd = fx(T["06 Muted Guitar (Zyn pluck; swap to sfizz)"], {{"ACE Delay", LV2}})
-- lead: dotted delay
local ld = fx(T["11 Lead Synth (Helm)"], {{"ACE Delay", LV2}})
-- choir: vocoder slot after the synth (TAL-Vocoder if present)
-- vocoder left out: add TAL-Vocoder-2 in the GUI with the recorded voice as modulator
-- toy piano: Track 3's tape
fx(T["13 Toy Piano (Dexed)"], {{"CHOWTapeModel", LV2}, {"CHOWTapeModel", VST3}})
-- chip arp: bit crush via ZynDistortion type 9 (intro only; automate bypass)
local cd = fx(T["04 Chip Arp (Surge square)"], {{"ZynDistortion", LV2}})

-- ---------------------------------------------------------------- Audio tracks
local A = {}
A.drone = audio_track("20 DRONE A (Track 3 sample)")
local deq = fx(A.drone, {{"ACE EQ", LV2}})
A.clicks = audio_track("21 KEY CLICKS (Track 3 sample)")
A.vocal = audio_track("22 LEAD VOCAL (record)"); connect(A.vocal, vocbus)
A.chop = audio_track("23 VOCAL CHOP +12 (pitch-shift the hook)"); connect(A.chop, vocbus); gain(A.chop, -8)
A.crowd = audio_track("24 CROWD (record friends)"); connect(A.crowd, crowdbus)
A.ring = audio_track("25 E6 RING + SILENCE"); gain(A.ring, -6)

s:save_state("", false, false, false, false)
LOG("saved")
for k, v in pairs(used) do LOG("USED|" .. k .. "|" .. v) end
