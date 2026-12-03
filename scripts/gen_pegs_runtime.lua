
local function itemNames(input)
    local names, list = {}, input:getPossibleInputItems()
    for i = 0, list:size() - 1 do names[#names + 1] = list:get(i):getFullName() end
    return names
end

-- "vanilla": igual ao esperado; "aplicada": ja aceita o item Homespun; "mudou": outro mod ou versao nova, nao mexer
local function state(recipe, count, lines)
    local inputs = recipe:getInputs()
    if inputs:size() ~= count then return "mudou" end
    local result = "vanilla"
    for _, n in ipairs(lines) do
        local input = inputs:get(n[1])
        if input:getAmount() ~= n[2] then return "mudou" end
        local names = itemNames(input)
        if #names == 2 and (names[1] == n[4] or names[2] == n[4]) then
            result = "aplicada"
        elseif not (#names == 1 and names[1] == n[3]) then
            return "mudou"
        end
    end
    return result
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

local function apply(recipe, def)
    if not recipe then return "faltando" end
    local st = state(recipe, def[1], def[2])
    if st ~= "vanilla" then return st end
    local ok, err = pcall(function()
        recipe:getInputs():clear()
        recipe:setProp1(nil) -- apontavam para as linhas antigas: OnScriptsLoaded acusaria "Duplicate Prop1"
        recipe:setProp2(nil)
        recipe:Load(recipe:getName(), "{ inputs {\n" .. def[3] .. "\n} }")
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
    local count, skipped = {}, {}
    local function run(list, getRecipe)
        for id, def in pairs(list) do
            local st = apply(getRecipe(id), def)
            count[st] = (count[st] or 0) + 1
            if st == "mudou" or st == "faltando" then skipped[#skipped + 1] = id .. " (" .. st .. ")" end
        end
    end
    run(RECIPES, function(id) return getScriptManager():getCraftRecipe(id) end)
    local entities, loaded = entityRecipes()
    if loaded > 0 then run(ENTITIES, function(id) return entities[id] end) end
    print(string.format("[Homespun] cavilha (%s): ok=%d ja=%d erro=%d pulada=%d construcoes_no_jogo=%d",
        when, count.ok or 0, count.aplicada or 0, count.erro or 0, #skipped, loaded))
    if #skipped > 0 then print("[Homespun] puladas: " .. table.concat(skipped, ", ")) end
end

-- clear + Load e idempotente (state() pula o que ja foi aplicado). Repete depois do boot por seguranca:
-- o jogo pode recarregar os scripts ao entrar num save ou servidor.
Events.OnGameBoot.Add(function() applyAll("OnGameBoot") end)
Events.OnGameStart.Add(function() applyAll("OnGameStart") end)
Events.OnServerStarted.Add(function() applyAll("OnServerStarted") end)
