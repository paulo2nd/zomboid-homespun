-- Acrescenta receitas e itens do Homespun a itens vanilla sem redeclarar o item no script.
-- Redeclarar um item em script zera todos os campos dele (o tipo item tem a flag ResetExisting), entao aqui o item
-- vanilla fica como o jogo o carregou e so a nossa parte entra.
-- Shared: o servidor e o cliente precisam da mesma lista (leitura, pesquisa e fumo rodam no servidor no B42).

-- revista -> receitas que ela tambem ensina. Literature:getLearnedRecipes() devolve a lista do script do item,
-- entao acrescentar nela vale tambem para revistas ja existentes no save.
local LEARNED = {
    ["Base.FarmingMag5"] = { "HS_MakeConfitJar" },
    ["Base.FishingMag2"] = { "HS_MakeFishingNetTwine" },
    ["Base.CookingMag4"] = { "HS_MakeChocolateCookieDoughClay", "HS_MakeChocolateChipCookieDoughClay",
        "HS_MakeOatmealCookieDoughClay", "HS_MakeSugarCookieDoughClay", "HS_MakeShortbreadCookieDoughClay" },
}

-- item -> receitas que pesquisar o item ensina. ResearchableRecipes so acrescenta (Item.addResearchableRecipe).
local RESEARCHABLE = {
    ["Base.Rake"] = { "HS_ForgeRakeHead" },
    ["Base.RakeHead"] = { "HS_ForgeRakeHead" },
}

-- Fumo: a vela de sebo acesa acende o fumo, como a vela vanilla. RequireInHandOrInventory nao tem getter e o
-- DoParam troca a lista inteira, entao a linha repete a lista vanilla (igual nos 7 itens) com o nosso item no fim.
local FIRE_SOURCES = "Base.CandleLit/Base.Matches/Base.Matchbox/Base.LighterDisposable/Base.Lighter/Base.LighterBBQ/"
    .. "Base.Lighter_Battery/Homespun.HS_TallowCandleLit"
local SMOKABLES = { "Base.CigarettePack", "Base.Cigar", "Base.CigaretteSingle", "Base.CigaretteRolled",
    "Base.Cigarillo", "Base.SmokingPipe_Tobacco", "Base.CanPipe_Tobacco" }

local function getItem(fullType)
    local item = getScriptManager():getItem(fullType)
    if not item then print("[Homespun] HS_ItemOverrides: item nao encontrado: " .. fullType) end
    return item
end

-- idempotente: roda em mais de um evento e pode encontrar as listas ja alteradas
local function applyAll()
    for fullType, recipes in pairs(LEARNED) do
        local item = getItem(fullType)
        local list = item and item:getLearnedRecipes()
        if list then
            for _, recipe in ipairs(recipes) do
                if not list:contains(recipe) then list:add(recipe) end
            end
        end
    end
    for fullType, recipes in pairs(RESEARCHABLE) do
        local item = getItem(fullType)
        if item then item:DoParam("ResearchableRecipes = " .. table.concat(recipes, ";")) end
    end
    for _, fullType in ipairs(SMOKABLES) do
        local item = getItem(fullType)
        if item then item:DoParam("RequireInHandOrInventory = " .. FIRE_SOURCES) end
    end
end

Events.OnGameBoot.Add(applyAll)
Events.OnGameStart.Add(applyAll)
Events.OnServerStarted.Add(applyAll)
