-- Tocha e vela de sebo acesas apagam ao ser guardadas num recipiente ou largadas no chao, como a vela vanilla
-- (Paulo, 2026-12-04). O vanilla faz isso so para Base.CandleLit e Base.Lantern_HurricaneLit, testando o tipo
-- direto em ISTransferAction:transferItem e ISDropWorldItemAction:complete; aqui o mesmo codigo, para os nossos itens.
-- Shared: no B42 as timed actions completam no servidor, entao vale em multiplayer.

require "TimedActions/ISTransferAction"
require "TimedActions/ISDropWorldItemAction"

local UNLIT = {
    ["Homespun.HS_TallowTorchLit"] = "Homespun.HS_TallowTorch",
    ["Homespun.HS_TallowCandleLit"] = "Homespun.HS_TallowCandle",
}

-- copia carga, condicao e favorito para a versao apagada (mesmos campos do vanilla)
local function unlitCopy(lit, unlitType)
    local unlit = instanceItem(unlitType)
    unlit:setUsedDelta(lit:getCurrentUsesFloat())
    unlit:setCondition(lit:getCondition())
    unlit:setFavorite(lit:isFavorite())
    return unlit
end

local originalTransfer = ISTransferAction.transferItem
function ISTransferAction:transferItem(character, item, srcContainer, destContainer, dropSquare)
    local result = originalTransfer(self, character, item, srcContainer, destContainer, dropSquare)
    local unlitType = result and UNLIT[result:getFullType()]
    -- so dentro de recipientes; no chao (floor) quem cuida e o ISDropWorldItemAction abaixo
    if unlitType and destContainer and destContainer:getType() ~= "floor" and destContainer:contains(result) then
        local unlit = unlitCopy(result, unlitType)
        destContainer:AddItem(unlit)
        destContainer:Remove(result)
        result = unlit
    end
    return result
end

local originalDrop = ISDropWorldItemAction.complete
function ISDropWorldItemAction:complete()
    local unlitType = self.item and UNLIT[self.item:getFullType()]
    if unlitType then
        local inv = self.character:getInventory()
        local unlit = unlitCopy(self.item, unlitType)
        inv:AddItem(unlit)
        sendAddItemToContainer(inv, unlit)
        inv:Remove(self.item)
        sendRemoveItemFromContainer(inv, self.item)
        self.item = unlit
    end
    return originalDrop(self)
end

-- v0.4 (Paulo, 2026-12-06): a lamparina de barro acesa apaga do mesmo jeito, como o lampiao vanilla.
UNLIT["Homespun.HS_ClayOilLampLit"] = "Homespun.HS_ClayOilLamp"
