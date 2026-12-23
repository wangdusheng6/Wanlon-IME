local L = {
  {g="alef",r="a",t="元音",c=0xE000},
  {g="bet",r="b",t="辅音",c=0xE001},
  {g="tsad",r="c",t="辅音",c=0xE002},
  {g="dalet",r="d",t="辅音",c=0xE003},
  {g="omecel",r="o",t="元音",c=0xE004},
  {g="epasel",r="eo",t="元音",c=0xE005},
  {g="fesh",r="f",t="辅音",c=0xE006},
  {g="gimeal",r="g",t="辅音",c=0xE007},
  {g="he",r="h",t="辅音",c=0xE008},
  {g="yod",r="i",t="元音",c=0xE009},
  {g="upasel",r="u",t="元音",c=0xE00A},
  {g="iupasel",r="y",t="元音",c=0xE00B},
  {g="ial",r="ia",t="元音",c=0xE00C},
  {g="ual",r="ua",t="元音",c=0xE00D},
  {g="omagal",r="uo",t="元音",c=0xE00E},
  {g="ieh",r="ie",t="元音",c=0xE00F},
  {g="yed",r="ye",t="元音",c=0xE010},
  {g="et",r="e",t="元音",c=0xE011},
  {g="jim",r="j",t="辅音",c=0xE012},
  {g="qu'ap",r="k",t="辅音",c=0xE013},
  {g="lamed",r="l",t="辅音",c=0xE014},
  {g="mul",r="m",t="辅音",c=0xE015},
  {g="nal",r="n",t="辅音",c=0xE016},
  {g="uet",r="ue",t="元音",c=0xE017},
  {g="eih",r="ei",t="元音",c=0xE018},
  {g="ueih",r="uei",t="元音",c=0xE019},
  {g="aw",r="ao",t="元音",c=0xE01A},
  {g="yaw",r="iao",t="元音",c=0xE01B},
  {g="ou",r="ou",t="元音",c=0xE01C},
  {g="you",r="iou",t="元音",c=0xE01D},
  {g="pel",r="p",t="辅音",c=0xE01E},
  {g="qof",r="q",t="辅音",c=0xE01F},
  {g="rol",r="r",t="辅音",c=0xE020},
  {g="siecam",r="s",t="辅音",c=0xE021},
  {g="taw",r="t",t="辅音",c=0xE022},
  {g="an",r="an",t="元音",c=0xE023},
  {g="yan",r="ian",t="元音",c=0xE024},
  {g="uan",r="uan",t="元音",c=0xE025},
  {g="iuan",r="yan",t="元音",c=0xE026},
  {g="eyin",r="en",t="元音",c=0xE027},
  {g="ayin",r="in",t="元音",c=0xE028},
  {g="uayin",r="un",t="元音",c=0xE029},
  {g="yayin",r="yun",t="元音",c=0xE02A},
  {g="awnt",r="ang",t="元音",c=0xE02B},
  {g="yawnt",r="iang",t="元音",c=0xE02C},
  {g="uawnt",r="uang",t="元音",c=0xE02D},
  {g="ewl",r="eng",t="元音",c=0xE02E},
  {g="yel",r="ing",t="元音",c=0xE02F},
  {g="uel",r="ung",t="元音",c=0xE030},
  {g="ol",r="ong",t="元音",c=0xE031},
  {g="yol",r="iong",t="元音",c=0xE032},
  {g="val",r="v",t="辅音",c=0xE033},
  {g="wal",r="w",t="辅音",c=0xE034},
  {g="xin",r="x",t="辅音",c=0xE035},
  {g="yid",r="y.",t="辅音",c=0xE036},
  {g="zayin",r="z",t="辅音",c=0xE037},
  {g="thet",r="th",t="辅音",c=0xE038},
  {g="thou",r="dh",t="辅音",c=0xE039},
  {g="shin",r="sh",t="辅音",c=0xE03A},
  {g="chayin",r="ch",t="辅音",c=0xE03B},
  {g="zhad",r="zh",t="辅音",c=0xE03C},
  {g="zur",r="dz",t="辅音",c=0xE03D},
  {g="lesh",r="l",t="辅音",c=0xE03E},
  {g="trol",r="tr",t="辅音",c=0xE03F},
  {g="drol",r="dr",t="辅音",c=0xE040},
  {g="qu'uiac",r="qw",t="辅音",c=0xE041},
  {g="ra",r="r",t="元音",c=0xE042},
  {g="resh",r="rr",t="辅音",c=0xE043}
}

local byGlyph, readingMap, vowelReadings, readingsSorted = {}, {}, {}, {}
for _, x in ipairs(L) do
  byGlyph[x.g] = x
  readingMap[x.r] = readingMap[x.r] or {}
  readingMap[x.r][#readingMap[x.r] + 1] = x.g
  if x.t == "元音" then vowelReadings[x.r] = true end
end
for r in pairs(readingMap) do readingsSorted[#readingsSorted + 1] = r end
table.sort(readingsSorted, function(a, b)
  if #a ~= #b then return #a > #b end
  return a < b
end)

local function u8(cp)
  if cp < 0x80 then return string.char(cp) end
  if cp < 0x800 then
    return string.char(0xC0 + math.floor(cp / 0x40), 0x80 + (cp % 0x40))
  end
  if cp < 0x10000 then
    return string.char(0xE0 + math.floor(cp / 0x1000), 0x80 + (math.floor(cp / 0x40) % 0x40), 0x80 + (cp % 0x40))
  end
  return string.char(0xF0 + math.floor(cp / 0x40000),
    0x80 + (math.floor(cp / 0x1000) % 0x40),
    0x80 + (math.floor(cp / 0x40) % 0x40),
    0x80 + (cp % 0x40))
end

-- 输出码位整体搬到「补充私用区 A」(U+F0000 起)：仍是私用区，不占拉丁区/中日韩区，
-- 但 Word / 记事本 只对这一段跑 OpenType（BMP 私用区它们只做码位→字形直连，不连笔）。
-- 字体里 BMP 与 plane-15 两套 cmap 都保留，旧文本照旧能显示。
local OUTPUT_PLANE15 = true
local P15 = 0xF0000 - 0xE000
local function u8o(cp)
  if OUTPUT_PLANE15 then cp = cp + P15 end
  return u8(cp)
end

local TONE = {}
for d = 1, 9 do TONE[d] = u8o(0xE044 + d - 1) end
local TONE_D = {}
for d = 1, 9 do TONE_D[TONE[d]] = d end

local function tokenize_seg(word)
  local memo = {}
  local function rec(i)
    if i > #word then return {} end
    if memo[i] ~= nil then
      if memo[i] == false then return nil end
      return memo[i]
    end
    for _, r in ipairs(readingsSorted) do
      if word:sub(i, i + #r - 1) == r then
        local rest = rec(i + #r)
        if rest then
          local out = { r }
          for _, v in ipairs(rest) do out[#out + 1] = v end
          memo[i] = out
          return out
        end
      end
    end
    memo[i] = false
    return nil
  end
  return rec(1)
end

local function tokenize(word)
  local tokens, breaks = {}, {}
  local segs = {}
  local cur = ""
  for i = 1, #word do
    local c = word:sub(i, i)
    if c == "'" then
      segs[#segs + 1] = cur
      cur = ""
    else
      cur = cur .. c
    end
  end
  segs[#segs + 1] = cur
  for si, seg in ipairs(segs) do
    if seg == "" then
      if si < #segs then breaks[#tokens] = true end
    else
      local toks = tokenize_seg(seg)
      if not toks then return nil end
      for _, t in ipairs(toks) do tokens[#tokens + 1] = t end
      if si < #segs then breaks[#tokens] = true end
    end
  end
  return tokens, breaks
end

local function parse_word(word, opts)
  opts = opts or {}
  local autoRa = (opts.autoRa ~= false)
  local rGlyph = opts.rGlyph or "rol"
  local tokens, breaks = tokenize(word)
  if not tokens then return nil end
  local letters = {}
  local tokenLetterIdx = {}
  local tokenIsVowel = {}
  for i = 1, #tokens do
    local t = tokens[i]
    local nextVowel = (i < #tokens) and (not breaks[i]) and vowelReadings[tokens[i + 1]] or false
    local prevVowel = (i > 1) and (not breaks[i - 1]) and vowelReadings[tokens[i - 1]] or false
    local afterBreak = (i > 1) and breaks[i - 1] or false
    if t == "l" then
      if nextVowel then letters[#letters + 1] = "lamed"
      elseif prevVowel then letters[#letters + 1] = "lesh"
      else letters[#letters + 1] = "lamed" end
    elseif t == "r" then
      if nextVowel or (i == 1 and not afterBreak) then letters[#letters + 1] = rGlyph
      else letters[#letters + 1] = "ra" end
    else
      local list = readingMap[t]
      if not list or #list == 0 then return nil end
      letters[#letters + 1] = list[1]
    end
    tokenLetterIdx[i] = #letters
    local g = byGlyph[letters[#letters]]
    tokenIsVowel[i] = g and g.t == "元音" or false
  end

  local rawUnits = {}
  local ui = 1
  while ui <= #tokens do
    if (not tokenIsVowel[ui]) and ui + 1 <= #tokens and tokenIsVowel[ui + 1] and not breaks[ui] then
      rawUnits[#rawUnits + 1] = { ti = ui, tj = ui + 2, vowelToken = ui + 1 }
      ui = ui + 2
    else
      rawUnits[#rawUnits + 1] = { ti = ui, tj = ui + 1, vowelToken = tokenIsVowel[ui] and ui or -1 }
      ui = ui + 1
    end
  end

  local expanded, oldToNew, autoAfter = {}, {}, {}
  if autoRa then
    for j = 1, #letters do
      local g = byGlyph[letters[j]]
      oldToNew[j] = #expanded + 1
      expanded[#expanded + 1] = letters[j]
      if g and g.t == "辅音" and g.g ~= "lesh" then
        local nx = letters[j + 1]
        if (not nx) or byGlyph[nx].t ~= "元音" then
          expanded[#expanded + 1] = "ra"
          autoAfter[j] = true
        end
      end
    end
  else
    for j = 1, #letters do
      oldToNew[j] = #expanded + 1
      expanded[#expanded + 1] = letters[j]
    end
  end

  local units = {}
  for _, ru in ipairs(rawUnits) do
    local firstOld = tokenLetterIdx[ru.ti]
    local lastOld = tokenLetterIdx[ru.tj - 1]
    local start = oldToNew[firstOld]
    local stop = oldToNew[lastOld] + (autoAfter[lastOld] and 2 or 1)
    local vowelIndex = -1
    if ru.vowelToken >= 0 then
      vowelIndex = oldToNew[tokenLetterIdx[ru.vowelToken]]
    elseif autoAfter[lastOld] then
      vowelIndex = oldToNew[lastOld] + 1
    end
    local uletters, utokens = {}, {}
    for k = start, stop - 1 do uletters[#uletters + 1] = expanded[k] end
    for ti = ru.ti, ru.tj - 1 do utokens[#utokens + 1] = tokens[ti] end
    units[#units + 1] = {
      tokens = utokens,
      code = table.concat(utokens),
      letterStart = start,
      letterStop = stop,
      letters = uletters,
      vowelIndex = vowelIndex,
      vowelLocal = vowelIndex >= 0 and (vowelIndex - start + 1) or -1
    }
  end
  return { letters = expanded, tokens = tokens, units = units }
end

local function parse(word)
  local p = parse_word(word)
  return p and p.letters or nil
end

-- 与 typing.html 完全一致：字母 + 每个辅音×元音组成 SYLLABLES
local SYLLABLES = {}
for _, x in ipairs(L) do
  local letters = { x.g }
  -- typing.html 的 autoRa：单个辅音（除 lesh）自动带一个 ra
  if x.t == "辅音" and x.g ~= "lesh" then letters = { x.g, "ra" } end
  SYLLABLES[#SYLLABLES + 1] = { code = x.r, letters = letters, kind = "letter" }
end
for _, c in ipairs(L) do
  if c.t == "辅音" then
    for _, v in ipairs(L) do
      if v.t == "元音" then
        if c.g == "lesh" then
          SYLLABLES[#SYLLABLES + 1] = { code = v.r .. "l", letters = { v.g, "lesh" }, kind = "syll" }
        else
          SYLLABLES[#SYLLABLES + 1] = { code = c.r .. v.r, letters = { c.g, v.g }, kind = "syll" }
        end
      end
    end
  end
end
-- consonant + vowel + lesh (C+V+l) units
for _, c in ipairs(L) do
  if c.t == "辅音" and c.g ~= "lesh" then
    for _, v in ipairs(L) do
      if v.t == "元音" then
        SYLLABLES[#SYLLABLES + 1] = { code = c.r .. v.r .. "l", letters = { c.g, v.g, "lesh" }, kind = "syll" }
      end
    end
  end
end

local function letters_text(letters)
  local text = ""
  for _, g in ipairs(letters) do
    local x = byGlyph[g]
    if not x then return nil end
    text = text .. u8o(x.c)
  end
  return text
end

local syll_prefix, syll_exact = {}, {}
for _, sy in ipairs(SYLLABLES) do
  if not syll_exact[sy.code] then syll_exact[sy.code] = sy end
  for i = 1, #sy.code do syll_prefix[sy.code:sub(1, i)] = true end
end
local function has_prefix(s) return syll_prefix[s] == true end
local function exact_unit(s) return syll_exact[s] end

local function last_vowel(letters)
  for i = #letters, 1, -1 do
    local g = byGlyph[letters[i]]
    if g and g.t == "元音" and g.g ~= "ra" then return i end
  end
  for i = #letters, 1, -1 do
    local g = byGlyph[letters[i]]
    if g and g.t == "元音" then return i end
  end
  return -1
end

local VOWEL_INDEX = {}
do
  local vi = 0
  for _, x in ipairs(L) do
    if x.t == "元音" then vi = vi + 1; VOWEL_INDEX[x.g] = vi - 1 end
  end
end

local prefs, prefs_loaded = {}, false
local function prefs_path()
  local base = os.getenv("APPDATA")
  if base then return base .. "\\Rime\\wanlon_prefs.txt" end
  return "C:/Users/DuDuCat/AppData/Roaming/Rime/wanlon_prefs.txt"
end
local function load_prefs()
  if prefs_loaded then return end
  prefs_loaded = true
  local f = io.open(prefs_path(), "r")
  if not f then return end
  for line in f:lines() do
    local k, v = line:match("^([^\t]+)\t(%d+)$")
    if k then prefs[k] = tonumber(v) or 0 end
  end
  f:close()
end
local function save_prefs()
  local f = io.open(prefs_path(), "w")
  if not f then return end
  local keys = {}
  for k in pairs(prefs) do keys[#keys + 1] = k end
  table.sort(keys)
  for _, k in ipairs(keys) do f:write(k, "\t", tostring(prefs[k]), "\n") end
  f:close()
end
local function cand_key(c)
  return c.code .. "|" .. table.concat(c.letters, ",")
end
local function record_choice(c)
  if not c then return end
  load_prefs()
  local k = cand_key(c)
  prefs[k] = (prefs[k] or 0) + 1
  save_prefs()
end

local function make_cands(input)
  if input == "" then return {} end
  load_prefs()
  local key = input:lower()
  local cands, seen = {}, {}
  local function add(letters, code, text_override, vowel_override)
    local text = text_override or letters_text(letters)
    if not text then return end
    if seen[text] then return end
    seen[text] = true
    cands[#cands + 1] = {
      text = text,
      code = code or input,
      letters = letters,
      vowelIndex = vowel_override or last_vowel(letters),
      order = #cands + 1
    }
  end
  -- typing.html 的 SYLLABLES 前缀候选：裸字母（含 lesh）与 C+V 全部参与
  for _, s in ipairs(SYLLABLES) do
    if s.code:sub(1, #key) == key then
      add(s.letters, s.code, nil, nil)
    end
  end
  if #cands > 0 then
    -- 默认保持 SYLLABLES/CV 原顺序；每选中一次，下次位置往前 5 位
    table.sort(cands, function(a, b)
      local ca = prefs[cand_key(a)] or 0
      local cb = prefs[cand_key(b)] or 0
      local pa = a.order - 5 * ca
      local pb = b.order - 5 * cb
      if pa ~= pb then return pa < pb end
      if ca ~= cb then return ca > cb end
      return a.order < b.order
    end)
    return cands
  end
  -- 没有 SYLLABLES 前缀匹配时，才按 typing.html 的 parseWord 给整词候选
  local p = parse_word(input)
  if p then
    local text = ""
    for _, g in ipairs(p.letters) do text = text .. u8o(byGlyph[g].c) end
    local vowelIndex = -1
    local last = p.units[#p.units]
    -- parse_word 的 vowelIndex 是 0-based，with_tone 用 1-based
    if last and last.vowelIndex and last.vowelIndex >= 0 then vowelIndex = last.vowelIndex + 1 end
    if vowelIndex < 0 then vowelIndex = last_vowel(p.letters) end
    add(p.letters, input, text, vowelIndex)
  end
  return cands
end

local M = {}
M.state = { pending = false, page = 0, lastInput = "" }
M.TONE = TONE
local function with_tone(letters, vowelIndex, tone)
  -- 与 typing.html 一致：声调只落在“本音节指定元音”上（ra 不参与选调）
  local target = -1
  if vowelIndex and vowelIndex >= 1 and vowelIndex <= #letters then
    local g = byGlyph[letters[vowelIndex]]
    if g and g.t == "元音" and g.g ~= "ra" then target = vowelIndex end
  end
  if target < 0 then target = last_vowel(letters) end
  local out = {}
  for i, g in ipairs(letters) do
    out[#out + 1] = u8o(byGlyph[g].c)
    if tone and i == target then out[#out + 1] = tone end
  end
  return table.concat(out)
end

M.make_cands = make_cands
M.with_tone = with_tone
M.record_choice = record_choice
M.has_prefix = has_prefix
M.exact_unit = exact_unit
M.letters_text = letters_text
M.parse = parse
M.parse_word = parse_word
M.byGlyph = byGlyph
return M
