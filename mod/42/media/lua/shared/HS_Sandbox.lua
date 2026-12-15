-- Opcoes de sandbox do Homespun que mexem em receitas e itens do proprio mod.
-- As de cavilha e portas ficam em HS_NailRecipes.lua; a gordura no abate em HS_AnimalFat.lua; o barbante tratado
-- usa OnAddToMenu = HS_TreatedTwineEnabled direto no script.
-- Shared: roda no servidor e nos clientes. As opcoes so existem depois que o mundo carrega, por isso
-- tudo roda em OnGameStart (cliente/single player) e OnServerStarted (servidor). Valores sempre calculados
-- a partir da base abaixo, nunca do valor atual, para rodar duas vezes sem acumular.

local function opt(key, default)
    local sv = SandboxVars and SandboxVars.Homespun
    if not sv or sv[key] == nil then return default end
    return sv[key]
end

-- menu: some a receita do barbante tratado e da rede quando a opcao TreatedTwine esta desligada
function HS_TreatedTwineEnabled()
    return opt("TreatedTwine", true)
end

-- alavanca, fivela de osso e forquilha (a troca nas receitas vanilla fica em HS_NailRecipes.lua)
function HS_WoodenLeverEnabled() return opt("WoodenLever", true) end
function HS_BoneBuckleEnabled() return opt("BoneBuckle", true) end
function HS_WoodenGambrelEnabled() return opt("WoodenGambrel", true) end

local function recipe(id)
    local r = getScriptManager():getCraftRecipe("Homespun." .. id)
    if not r then print("[Homespun] sandbox: receita nao encontrada " .. id) end
    return r
end

-- troca um bloco inteiro (inputs ou outputs) e resolve os itens de novo, como no HS_NailRecipes.lua
local function reload(r, block, body)
    local ok, err = pcall(function()
        if block == "inputs" then r:getInputs():clear() else r:getOutputs():clear() end
        -- OnScriptsLoaded marca Prop1/Prop2 de novo a partir das entradas; sem limpar acusa "Duplicate Prop1"
        -- mesmo quando so as saidas mudaram (HS_MakeWoodenPeg, HS_SplitLogWedge)
        r:setProp1(nil)
        r:setProp2(nil)
        r:Load(r:getName(), "{ " .. block .. " {\n" .. body .. "\n} }")
        r:OnScriptsLoaded(nil)
        r:OnPostWorldDictionaryInit()
    end)
    if not ok then print("[Homespun] sandbox: ERRO em " .. r:getName() .. ": " .. tostring(err)) end
end

local function setProp(r, text)
    local ok, err = pcall(function() r:Load(r:getName(), "{ " .. text .. " }") end)
    if not ok then print("[Homespun] sandbox: ERRO em " .. r:getName() .. ": " .. tostring(err)) end
end

local function applyAll(when)
    local r

    -- cavilhas por galho (tabua da 3x) e tempo para entalhar (base 150 do galho, 250 da tabua)
    for _, p in ipairs({ { "HS_MakeWoodenPeg", 1, 150 }, { "HS_MakeWoodenPegsFromPlank", 3, 250 } }) do
        r = recipe(p[1])
        if r then
            reload(r, "outputs", "item " .. opt("PegsPerBranch", 3) * p[2] .. " Homespun.HS_WoodenPeg,")
            setProp(r, "time = " .. math.floor(p[3] * opt("PegCarveTime", 1.0) + 0.5) .. ",")
        end
    end

    -- gorduras por sebo
    r = recipe("HS_RenderTallow")
    if r then reload(r, "inputs",
        "item " .. opt("FatPerTallow", 2) .. " [Homespun.HS_AnimalFat] flags[ItemCount],\n" ..
        "item 1 [Base.TinCanEmpty;Base.WaterRationCanEmpty;Base.Saucepan;Base.SaucepanCopper;Base.Pot;Base.PotForged;" ..
        "Base.RoastingPan;Base.ClayJar;Base.ClayJarGlazed;Homespun.HS_ClayCookingPot] mode:keep,") end

    -- tabuas (pranchas brutas) por tora
    r = recipe("HS_SplitLogWedge")
    if r then reload(r, "outputs",
        "item " .. opt("PlanksPerLog", 2) .. " Homespun.HS_RoughPlank,\nitem 1 Base.Splinters,") end

    -- Entalhe exigido para cunhas
    r = recipe("HS_CarveWoodenWedge")
    if r then
        local ok, err = pcall(function()
            r:clearRequiredSkills()
            r:addRequiredSkill(Perks.Carving, opt("WedgeCarvingLevel", 5))
        end)
        if not ok then print("[Homespun] sandbox: ERRO no nivel da cunha: " .. tostring(err)) end
    end

    -- cola de couro por conserto
    r = recipe("HS_FixWithHideGlue")
    if r then reload(r, "inputs",
        "item 1 tags[base:repairwithglue] mode:keep flags[Prop2;IsDamaged],\n" ..
        "item " .. opt("GluePerRepair", 3) .. " [Homespun.HS_HideGlue] flags[Prop1],") end

    -- conserva na gordura e rede de barbante tratado pedem aprender
    local learn = opt("RecipesNeedLearning", true) and "true" or "false"
    for _, id in ipairs({ "HS_MakeConfitJar", "HS_MakeFishingNetTwine" }) do
        r = recipe(id)
        if r then setProp(r, "NeedToBeLearn = " .. learn .. ",") end
    end

    -- duracao da tocha: base 0.04 por uso (25 usos de 10 min, ~4h); 1,9x da ~7h50, menos que o lampiao (~23h40)
    local delta = 0.04 / opt("TorchDuration", 1.0)
    for _, id in ipairs({ "Homespun.HS_TallowTorch", "Homespun.HS_TallowTorchLit" }) do
        local item = getScriptManager():getItem(id)
        if item then item:setUseDelta(delta) end
    end

    -- duracao da lamparina de barro: base 0.0125 por uso (80 usos de 10 min, ~13h20 por recarga de 2 sebos).
    -- No maximo (1,4x) da ~18h30, menos que uma recarga do lampiao (~23h40).
    delta = 0.0125 / opt("LampDuration", 1.0)
    for _, id in ipairs({ "Homespun.HS_ClayOilLamp", "Homespun.HS_ClayOilLampLit" }) do
        local item = getScriptManager():getItem(id)
        if item then item:setUseDelta(delta) end
    end

    -- Entalhe exigido para a alavanca
    r = recipe("HS_CarveWoodenLever")
    if r then
        local ok, err = pcall(function()
            r:clearRequiredSkills()
            r:addRequiredSkill(Perks.Carving, opt("WoodenLeverCarvingLevel", 7))
        end)
        if not ok then print("[Homespun] sandbox: ERRO no nivel da alavanca: " .. tostring(err)) end
    end

    -- durabilidade da enxada de pedra, da pinca de vidro, da tenaz reforcada e do pente de osso. Muda o script do item
    -- no servidor e nos clientes ao carregar o mundo (antes de qualquer craft), entao os dois lados criam o item igual.
    -- Itens ja feitos guardam a condicao com que nasceram.
    for _, it in ipairs({ { "Homespun.HS_StoneHoe", "StoneHoeDurability", 4 }, { "Homespun.HS_WoodenJacks", "WoodenJacksDurability", 3 },
        { "Homespun.HS_ReinforcedWoodenTongs", "ReinforcedTongsDurability", 5 }, { "Homespun.HS_BoneShearingComb", "BoneCombDurability", 5 } }) do
        local item = getScriptManager():getItem(it[1])
        if item then item:setConditionMax(opt(it[2], it[3])) end
    end

    print("[Homespun] sandbox aplicado (" .. when .. ")")
end

Events.OnGameStart.Add(function() applyAll("OnGameStart") end)
Events.OnServerStarted.Add(function() applyAll("OnServerStarted") end)

