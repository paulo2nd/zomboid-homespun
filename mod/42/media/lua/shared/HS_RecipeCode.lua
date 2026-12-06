-- Cabeca de maca de pedra (Paulo, 2026-12-05): mantem a regra do jogo (condicao sorteada pela pericia,
-- RecipeCodeOnCreate.minorCondition) e tira 30% depois, por ser feita sem ferramenta de metal.
-- Shared: o OnCreate roda onde a receita e executada (servidor em multiplayer); syncItemFields manda aos clientes.
--
-- Tudo dentro de pcall (2026-12-06): o ISHandcraftAction chama o OnCreate ANTES de consumir os materiais e de
-- seguir para o proximo item do "fazer varios". Se o OnCreate der erro, o item sai mas a pedra nao e gasta e a fila
-- para. Com o pcall, um erro aqui so deixa a condicao como o jogo sorteou e fica registrado no console.txt.

local function reduce(craftRecipeData, character)
    RecipeCodeOnCreate.minorCondition(craftRecipeData, character)
    local items = craftRecipeData:getAllCreatedItems()
    for i = 0, items:size() - 1 do
        local item = items:get(i)
        item:setCondition(math.max(1, math.floor(item:getCondition() * 0.7 + 0.5)))
        if item:getContainer() then item:syncItemFields() end
    end
end

function HS_StoneMaceHeadCondition(craftRecipeData, character)
    local ok, err = pcall(reduce, craftRecipeData, character)
    if not ok then print("[Homespun] HS_StoneMaceHeadCondition: ERRO " .. tostring(err)) end
end
