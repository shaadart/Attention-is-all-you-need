local s = load_session("/home/shaad/Music/Attention is all you need/2/Track2_Ardour", "AIAYN_Track2")
assert(s, "load failed")
io.stderr:write("VAL| loaded " .. s:name() .. "\n")
local n = 0
for r in s:get_routes():iter() do
  n = n + 1
  local t = r:to_track()
  local regs = "-"
  if not t:isnil() then
    local pl = t:playlist()
    if pl then regs = tostring(pl:region_list():size()) end
  end
  io.stderr:write(string.format("VAL| %-45s regions=%s procs=%d\n", r:name(), regs, (function() local c=0; local i=0; while true do local p=r:nth_processor(i); if p:isnil() then break end; c=c+1; i=i+1 end; return c end)()))
end
io.stderr:write("VAL| routes " .. n .. "\n")
local tm = Temporal.TempoMap.read()
io.stderr:write("VAL| tempo at bar 1: " .. tm:tempo_at(Temporal.timepos_t(0)):quarter_notes_per_minute() .. "\n")
io.stderr:write("VAL| tempo at bar 58: " .. tm:tempo_at(Temporal.timepos_t(Temporal.Beats(57*4,0))):quarter_notes_per_minute() .. "\n")
io.stderr:write("VAL| tempo at bar 73: " .. tm:tempo_at(Temporal.timepos_t(Temporal.Beats(72*4,0))):quarter_notes_per_minute() .. "\n")
io.stderr:write("VAL| markers " .. s:locations():list():size() .. "\n")
io.stderr:write("VAL| session end seconds " .. (s:locations():session_range_location():_end():samples() / 48000) .. "\n")
s:save_state("", false, false, false, false)
io.stderr:write("VAL| resaved\n")
