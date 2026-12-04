
-- Opcoes de sandbox (docs/sandbox-opcoes.md). So sao conhecidas depois que o mundo carrega; no boot valem os padroes.
local function sandbox()
    local sv = SandboxVars and SandboxVars.Homespun or {}
    local function v(key, default) if sv[key] == nil then return default end return sv[key] end
    return {
        pegMaxWoodwork = v("PegMaxWoodwork", 3),
        door1 = v("DoorPartsLvl1", true),
        doorX = v("DoorPartsAllLevels", false),
        buckle = v("BoneBuckle", true),
        gambrel = v("WoodenGambrel", true),
    }
end

local function enabled(kind, ww, opt)
    if kind == "peg" then return ww <= opt.pegMaxWoodwork end
    if kind == "door1" then return opt.door1 end
    if kind == "doorX" then return opt.doorX end
    if kind == "buckle" then return opt.buckle end
    if kind == "gambrel" then return opt.gambrel end
    return false
end

local function itemNames(input)
    local names, list = {}, input:getPossibleInputItems()
    for i = 0, list:size() - 1 do names[#names + 1] = list:get(i):getFullName() end
    return names
end

-- Para cada linha trocavel: true = ja aceita o item Homespun, false = vanilla. nil = outro mod ou versao nova: nao mexer.
local function current(recipe, def)
    local inputs = recipe:getInputs()
    if inputs:size() ~= #def[2] then return nil end
    local state = {}
    for i, s in ipairs(def[3]) do
        local input = inputs:get(s[1])
        if input:getAmount() ~= s[2] then return nil end
        local names = itemNames(input)
        if #names == 2 and (names[1] == s[4] or names[2] == s[4]) then
            state[i] = true
        elseif #names == 1 and names[1] == s[3] then
            state[i] = false
        else
            return nil
        end
    end
    return state
end

-- CraftRecipe de cada construcao, pelo mesmo caminho do vanilla (ISBuildIsoEntity.GetAllBuildableEntities).
-- A lista so existe depois que o mundo carrega (em OnGameBoot vem vazia).
local function entityRecipes()
    local byName, n, infos = {}, 0, SpriteConfigManager.GetObjectInfoList()
    for i = 0, infos:size() - 1 do
        local info = infos:get(i)
        if info:getScript() and info:getRecipe() then
            local name = info:getScript():getName():gsub("^Base%.", "")
            byName[name] = info:getRecipe():getCraftRecipe()
            n = n + 1
        end
    end
    return byName, n -- n em vez de next(): next nao existe no Lua do PZ (Kahlua)
end

local function apply(recipe, def, opt)
    if not recipe then return "faltando" end
    local cur = current(recipe, def)
    if not cur then return "mudou" end
    local lines, same = {}, true
    for i, l in ipairs(def[2]) do lines[i] = l end
    for i, s in ipairs(def[3]) do
        local want = enabled(s[5], def[1], opt)
        if want then lines[s[1] + 1] = s[6] end
        if want ~= cur[i] then same = false end
    end
    if same then return "ja" end
    local ok, err = pcall(function()
        recipe:getInputs():clear()
        recipe:setProp1(nil) -- apontavam para as linhas antigas: OnScriptsLoaded acusaria "Duplicate Prop1"
        recipe:setProp2(nil)
        recipe:Load(recipe:getName(), "{ inputs {\n" .. table.concat(lines, "\n") .. "\n} }")
        -- Load so le o texto; os itens de cada linha so sao resolvidos aqui. ScriptLoadMode nao e lido pelo Java, nil serve.
        recipe:OnScriptsLoaded(nil)
        recipe:OnPostWorldDictionaryInit()
    end)
    if not ok then
        print("[Homespun] ERRO ao aplicar cavilha em " .. recipe:getName() .. ": " .. tostring(err))
        return "erro"
    end
    return "ok"
end

local function applyAll(when)
    local opt = sandbox()
    local count, skipped = {}, {}
    local function run(list, getRecipe)
        for id, def in pairs(list) do
            local st = apply(getRecipe(id), def, opt)
            count[st] = (count[st] or 0) + 1
            if st == "mudou" or st == "faltando" then skipped[#skipped + 1] = id .. " (" .. st .. ")" end
        end
    end
    run(RECIPES, function(id) return getScriptManager():getCraftRecipe(id) end)
    local entities, loaded = entityRecipes()
    if loaded > 0 then run(ENTITIES, function(id) return entities[id] end) end
    print(string.format("[Homespun] cavilha (%s): ok=%d ja=%d erro=%d pulada=%d construcoes_no_jogo=%d (cavilha ate Woodwork %d, portas nivel1=%s outras=%s)",
        when, count.ok or 0, count.ja or 0, count.erro or 0, #skipped, loaded,
        opt.pegMaxWoodwork, tostring(opt.door1), tostring(opt.doorX)))
    if #skipped > 0 then print("[Homespun] puladas: " .. table.concat(skipped, ", ")) end
end

-- Reescreve so o que difere do desejado, entao pode rodar varias vezes. No boot usa os padroes; ao carregar
-- o mundo (OnGameStart no cliente, OnServerStarted no servidor) usa as opcoes do save.
Events.OnGameBoot.Add(function() applyAll("OnGameBoot") end)
Events.OnGameStart.Add(function() applyAll("OnGameStart") end)
Events.OnServerStarted.Add(function() applyAll("OnServerStarted") end)
