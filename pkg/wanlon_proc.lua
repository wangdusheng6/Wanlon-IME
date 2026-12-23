-- Wanlon Lua processor: 选候选立即上屏 CV -> 0-9/回车加声调
local C = require("wanlon_common")
local make_cands = C.make_cands
local TONE = C.TONE
local state = C.state

local pending = false        -- 候选以 PUA preedit 显示，等待声调
local pending_text = ""
local pending_letters = nil
local pending_vowel = -1
local selfCommit = false

local function dbg(msg)
  local f = io.open("C:/Users/DuDuCat/AppData/Local/Temp/wanlon_lua_debug.log", "a")
  if f then f:write(os.date("%H:%M:%S ") .. tostring(msg) .. "\n"); f:close() end
end

local function force_chinese(env)
  local ctx = env.engine.context
  local a, b = "?", "?"
  pcall(function() a = tostring(ctx:get_option("ascii_mode")) end)
  pcall(function() b = tostring(env.engine:get_option("ascii_mode")) end)
  if a == "true" or b == "true" then
    pcall(function() ctx:set_option("ascii_mode", false) end)
  end
  return a .. "/" .. b
end

local function get_input(ctx)
  local ok, v = pcall(function() return ctx.input end)
  if ok and type(v) == "string" then return v end
  ok, v = pcall(function() return ctx:get_input() end)
  if ok and type(v) == "string" then return v end
  return ""
end

local function commit(env, text)
  selfCommit = true
  pcall(function() env.engine:commit_text(text) end)
  pcall(function() env.engine.context:clear() end)
  selfCommit = false
end

local M = {}

function M.init(env)
  pcall(function() env.engine.context:set_option("ascii_mode", false) end)
  pcall(function()
    local cm = env.engine.context.commit_notifier
    if cm and cm.connect then
      cm:connect(function(ctx)
        if selfCommit then return end
        local t
        pcall(function() t = ctx:get_commit_text() end)
        if not t then pcall(function() t = ctx.commit_text end) end
        if type(t) ~= "string" or #t == 0 or string.byte(t, 1) ~= 0xEE then return end
        for d = 1, 9 do if t == TONE[d] then return end end
        pending = true
        pending_text = t
        pending_letters = nil
        pending_vowel = -1
        dbg("CLICK_COMMIT len=" .. tostring(#t))
      end)
    end
  end)
end

function M.func(key, env)
  local ascii = force_chinese(env)
  local kc = key.keycode
  dbg("P key=" .. tostring(kc) .. " ascii=" .. ascii .. " pending=" .. tostring(pending))
  if key:release() then return 2 end
  local input = get_input(env.engine.context)

  if pending then
    if kc == 13 or kc == 65293 then
      commit(env, pending_text)
      pending = false; pending_text = ""; pending_letters = nil; pending_vowel = -1
      state.page = 0; state.lastInput = ""
      dbg("TONE_ENTER_COMMIT")
      return 1
    end
    if kc >= 0x30 and kc <= 0x39 then
      local d = kc - 0x30
      local text = pending_text
      if d > 0 then
        if pending_letters and pending_vowel and pending_vowel > 0 then
          text = C.with_tone(pending_letters, pending_vowel, TONE[d])
        else
          text = pending_text .. TONE[d]
        end
      end
      commit(env, text)
      pending = false; pending_text = ""; pending_letters = nil; pending_vowel = -1
      state.page = 0; state.lastInput = ""
      dbg("ADD_TONE d=" .. tostring(d))
      return 1
    end
    commit(env, pending_text)
    pending = false; pending_text = ""; pending_letters = nil; pending_vowel = -1
    dbg("TONE0_NONDIGIT")
    return 2
  end

  if input ~= "" then
    local ch = nil
    if kc >= 97 and kc <= 122 and not key:ctrl() and not key:alt() and not key:super() then
      ch = string.char(kc)
    end
    if ch then
      local prospective = input:lower() .. ch
      if not C.has_prefix(prospective) then
        local unit = C.exact_unit(input:lower())
        local is_coda_l = false
        if unit and ch == "l" then
          local lastg = unit.letters[#unit.letters]
          local lx = lastg and C.byGlyph[lastg]
          if lx and lx.t == "元音" then is_coda_l = true end
        end
        if unit and not is_coda_l then
          commit(env, C.letters_text(unit.letters))
          state.page = 0; state.lastInput = ""
          dbg("AUTO_COMPLETE " .. input)
          return 2
        end
      end
    end
  end

  if input ~= "" then
    if state.lastInput ~= input then state.lastInput = input; state.page = 0 end
    local isPlus = (kc == 0x2B) or (kc == 0x3D and key:shift())
    local isEqual = (kc == 0x3D and not key:shift())
    local isMinus = (kc == 0x2D)
    if isPlus or isEqual or isMinus then
      local cands = make_cands(input:lower())
      local pages = math.max(1, math.ceil(#cands / 9))
      if pages > 1 then
        local delta = isMinus and -1 or 1
        state.page = math.max(0, math.min(pages - 1, state.page + delta))
        pcall(function() env.engine.context:refresh_non_confirmed_composition() end)
        return 1
      end
      return 2
    end
  end

  if input ~= "" and (kc == 32 or kc == 13 or kc == 65293 or (kc >= 0x31 and kc <= 0x39)) then
    local cands = make_cands(input:lower())
    local firstKey = (kc == 32 or kc == 13 or kc == 65293)
    local idx = firstKey and (state.page * 9 + 1) or (state.page * 9 + (kc - 0x30))
    local c = cands[idx]
    if c then
      C.record_choice(c)
      pending = true
      pending_text = c.text
      pending_letters = c.letters
      pending_vowel = c.vowelIndex or -1
      local ctx = env.engine.context
      pcall(function() ctx:clear() end)
      pcall(function() ctx:push_input(c.text) end)
      state.page = 0; state.lastInput = ""
      dbg("SELECT_PREEDIT idx=" .. tostring(idx) .. " textlen=" .. tostring(#c.text) .. " vowel=" .. tostring(pending_vowel))
      return 1
    end
  end
  return 2
end

return M
