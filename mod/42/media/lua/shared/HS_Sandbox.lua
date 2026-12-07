-- Opcoes de sandbox do Homespun (docs/sandbox-opcoes.md) que mexem em receitas e itens do proprio mod.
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

-- menu: some a receita do barbante tratado e da rede quando a opcao esta desligada (opcao 21)
function HS_TreatedTwineEnabled()
    return opt("TreatedTwine", true)
end

-- lote 5: alavanca, fivela de osso e forquilha (a troca nas receitas vanilla fica em HS_NailRecipes.lua)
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

    -- 2. cavilhas por galho / 3. tempo para entalhar (base 150)
    r = recipe("HS_MakeWoodenPeg")
    if r then
        reload(r, "outputs", "item " .. opt("PegsPerBranch", 3) .. " Homespun.HS_WoodenPeg,")
        setProp(r, "time = " .. math.floor(150 * opt("PegCarveTime", 1.0) + 0.5) .. ",")
    end

    -- 8. gorduras por sebo
    r = recipe("HS_RenderTallow")
    if r then reload(r, "inputs",
        "item " .. opt("FatPerTallow", 2) .. " [Homespun.HS_AnimalFat] flags[ItemCount],\n" ..
        "item 1 [Base.TinCanEmpty;Base.WaterRationCanEmpty;Base.Saucepan;Base.SaucepanCopper;Base.Pot;Base.PotForged;" ..
        "Base.RoastingPan;Base.ClayJar;Base.ClayJarGlazed;Homespun.HS_ClayCookingPot] mode:keep,") end

    -- 13. tabuas (pranchas brutas) por tora
    r = recipe("HS_SplitLogWedge")
    if r then reload(r, "outputs",
        "item " .. opt("PlanksPerLog", 2) .. " Homespun.HS_RoughPlank,\nitem 1 Base.Splinters,") end

    -- 15. Entalhe exigido para cunhas
    r = recipe("HS_CarveWoodenWedge")
    if r then
        local ok, err = pcall(function()
            r:clearRequiredSkills()
            r:addRequiredSkill(Perks.Carving, opt("WedgeCarvingLevel", 5))
        end)
        if not ok then print("[Homespun] sandbox: ERRO no nivel da cunha: " .. tostring(err)) end
    end

    -- 19. cola de couro por conserto
    r = recipe("HS_FixWithHideGlue")
    if r then reload(r, "inputs",
        "item 1 tags[base:repairwithglue] mode:keep flags[Prop2;IsDamaged],\n" ..
        "item " .. opt("GluePerRepair", 3) .. " [Homespun.HS_HideGlue] flags[Prop1],") end

    -- 22. conserva com tampa de madeira e rede de barbante tratado pedem aprender
    local learn = opt("RecipesNeedLearning", true) and "true" or "false"
    for _, id in ipairs({ "HS_MakeJarSealed", "HS_MakeFishingNetTwine" }) do
        r = recipe(id)
        if r then setProp(r, "NeedToBeLearn = " .. learn .. ",") end
    end

    -- 9. duracao da tocha: base 0.006 por uso; 1,9x ainda gasta mais que a vela do jogo (0.003)
    local delta = 0.006 / opt("TorchDuration", 1.0)
    for _, id in ipairs({ "Homespun.HS_TallowTorch", "Homespun.HS_TallowTorchLit" }) do
        local item = getScriptManager():getItem(id)
        if item then item:setUseDelta(delta) end
    end

    -- lote 5: Entalhe exigido para a alavanca
    r = recipe("HS_CarveWoodenLever")
    if r then
        local ok, err = pcall(function()
            r:clearRequiredSkills()
            r:addRequiredSkill(Perks.Carving, opt("WoodenLeverCarvingLevel", 7))
        end)
        if not ok then print("[Homespun] sandbox: ERRO no nivel da alavanca: " .. tostring(err)) end
    end

    -- lote 5: durabilidade da enxada de pedra e da pinca de vidro. Muda o script do item no servidor e nos
    -- clientes ao carregar o mundo (antes de qualquer craft), entao os dois lados criam o item igual.
    -- Itens ja feitos guardam a condicao com que nasceram.
    for _, it in ipairs({ { "Homespun.HS_StoneHoe", "StoneHoeDurability", 4 }, { "Homespun.HS_WoodenJacks", "WoodenJacksDurability", 3 } }) do
        local item = getScriptManager():getItem(it[1])
        if item then item:setConditionMax(opt(it[2], it[3])) end
    end

    print("[Homespun] sandbox aplicado (" .. when .. ")")
end

Events.OnGameStart.Add(function() applyAll("OnGameStart") end)
Events.OnServerStarted.Add(function() applyAll("OnServerStarted") end)

-- v0.4 (Paulo, 2026-12-06): a conserva na gordura segue a opcao 22 (pedir aprender), como a conserva com tampa de madeira.
-- Bloco separado para nao mexer no applyAll acima; usa as mesmas funcoes locais (opt, recipe, setProp).
local function applyV04(when)
    local r = recipe("HS_MakeConfitJar")
    if r then setProp(r, "NeedToBeLearn = " .. (opt("RecipesNeedLearning", true) and "true" or "false") .. ",") end
end

Events.OnGameStart.Add(function() applyV04("OnGameStart") end)
Events.OnServerStarted.Add(function() applyV04("OnServerStarted") end)
