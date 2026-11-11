-- capture route outputs into the session's empty audio tracks, on a SCRATCH COPY only.
-- args: dir snap t0 t1 speed  src1 [src2 [src3]]
local dir, snap, t0, t1, speed = arg[1], arg[2], tonumber(arg[3]), tonumber(arg[4]), arg[5]
local RECS = {"22 LEAD VOCAL (record)", "23 VOCAL CHOP +12 (pitch-shift the hook)", "24 CROWD (record friends)"}
local backend = AudioEngine:set_backend("None (Dummy)", "", "")
if speed and speed ~= "" then backend:set_driver(speed) end
local s = load_session(dir, snap)
assert(s, "no session")
local sr = s:nominal_sample_rate()
ARDOUR.LuaAPI.usleep(6000000)
for i = 6, #arg do
  local src = s:route_by_name(arg[i]); assert(not src:isnil(), "no route " .. arg[i])
  local t = s:route_by_name(RECS[i-5]); assert(not t:isnil())
  t:input():disconnect_all(nil); t:output():disconnect_all(nil)
  for c = 0, 1 do print(arg[i], c, t:input():audio(c):connect(src:output():audio(c):name())) end
  t:to_track():rec_enable_control():set_value(1, PBD.GroupControlDisposition.NoGroup)
end
io.stdout:flush()
ARDOUR.LuaAPI.usleep(1000000)
s:request_locate(math.floor(t0*sr), false, ARDOUR.LocateTransportDisposition.MustStop, ARDOUR.TransportRequestSource.TRS_UI)
ARDOUR.LuaAPI.usleep(1500000)
s:maybe_enable_record(false)
s:request_roll(ARDOUR.TransportRequestSource.TRS_UI)
while s:transport_sample()/sr < t1 do ARDOUR.LuaAPI.usleep(100000) end
s:request_stop(false, false, ARDOUR.TransportRequestSource.TRS_UI)
ARDOUR.LuaAPI.usleep(3000000)
print("done at", s:transport_sample()/sr) io.stdout:flush()
close_session()
quit()
