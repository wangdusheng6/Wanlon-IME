local function dbg(msg)
  local f = io.open("C:/Users/DuDuCat/AppData/Local/Temp/wanlon_lua_debug.log", "a")
  if f then f:write(os.date("%H:%M:%S ") .. tostring(msg) .. "\n"); f:close() end
end
dbg("TRANSLATOR_TOP")
local okreq, C = pcall(require, "wanlon_common")
dbg("REQUIRE ok=" .. tostring(okreq) .. " err=" .. tostring(okreq and "" or C))
if not okreq then return {} end
local state = C.state
local make_cands = C.make_cands

local M = {}

function M.func(input, seg, env)
  dbg("T input=" .. tostring(input) .. " seg=" .. tostring(seg.start) .. "-" .. tostring(seg._end))
  if input == "" then return end
  if state.lastInput ~= input then state.lastInput = input; state.page = 0 end
  local okm, cands = pcall(make_cands, input:lower())
  dbg("T make ok=" .. tostring(okm) .. " err=" .. tostring(okm and "" or cands) .. " n=" .. tostring(type(cands) == "table" and #cands or -1))
  if type(cands) ~= "table" then return end
  local start = state.page * 9
  for i = start + 1, math.min(start + 9, #cands) do
    local c = cands[i]
    if c then
      local ok, cand = pcall(function()
        return Candidate("wanlon", seg.start, seg._end, c.text, c.code)
      end)
      if not ok or not cand then
        ok, cand = pcall(function() return Candidate(c.text, c.code) end)
      end
      dbg("T cand ok=" .. tostring(ok) .. " err=" .. tostring((not ok) and cand or "") .. " text1=" .. tostring(c.text and string.byte(c.text, 1)) .. " code=" .. tostring(c.code))
      if ok and cand then yield(cand) end
    end
  end
end

return M
