-- Cabeca de maca de pedra: a condicao sorteada pelo OnCreate vanilla (RecipeCodeOnCreate.minorCondition) perde 30%.
-- Roda depois do performRecipe original, com os materiais ja gastos e as ferramentas ja desgastadas, e nao num
-- OnCreate em Lua: no servidor, OnCreate em Lua que chama Java estoura NullPointerException em ReturnValues.put
-- e interrompe a receita antes de gastar os materiais.
-- Shared: roda no servidor (complete) e no single player (perform).

require "Entity/TimedActions/ISHandcraftAction"

local RECIPE = "HS_MakeStoneMaceHead"

local function reduce(action)
    local name = action.craftRecipe and action.craftRecipe:getName()
    if not name or not string.find(name, RECIPE, 1, true) then return end
    local data = action.logic and action.logic:getRecipeData()
    local items = data and data:getAllCreatedItems()
    if not items then return end
    for i = 0, items:size() - 1 do
        local item = items:get(i)
        item:setCondition(math.max(1, math.floor(item:getCondition() * 0.7 + 0.5)))
        if item:getContainer() then item:syncItemFields() end
    end
end

local originalPerformRecipe = ISHandcraftAction.performRecipe
function ISHandcraftAction:performRecipe()
    originalPerformRecipe(self)
    local ok, err = pcall(reduce, self)
    if not ok then print("[Homespun] cabeca de maca (30%): ERRO " .. tostring(err)) end
end
