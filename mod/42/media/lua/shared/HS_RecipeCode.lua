-- Cabeca de maca de pedra (Paulo, 2026-12-05): mantem a regra do jogo (condicao sorteada pela pericia,
-- RecipeCodeOnCreate.minorCondition) e tira 30% depois, por ser feita sem ferramenta de metal.
-- Shared: o OnCreate roda onde a receita e executada (servidor em multiplayer); syncItemFields manda aos clientes.

function HS_StoneMaceHeadCondition(craftRecipeData, character)
    RecipeCodeOnCreate.minorCondition(craftRecipeData, character)
    local items = craftRecipeData:getAllCreatedItems()
    for i = 0, items:size() - 1 do
        local item = items:get(i)
        item:setCondition(math.max(1, math.floor(item:getCondition() * 0.7 + 0.5)))
        item:syncItemFields()
    end
end
