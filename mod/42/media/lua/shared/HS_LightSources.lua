-- Tocha, vela de sebo e lamparina de barro acesas apagam ao ser guardadas num recipiente ou largadas no chao, como a
-- vela e o lampiao vanilla. O vanilla faz isso so para Base.CandleLit e Base.Lantern_HurricaneLit, testando o tipo
-- direto em ISTransferAction:transferItem e ISDropWorldItemAction:complete; aqui o mesmo codigo, para os nossos itens.
-- Shared: no B42 as timed actions completam no servidor, entao vale em multiplayer.

require "TimedActions/ISTransferAction"
require "TimedActions/ISDropWorldItemAction"
require "Entity/TimedActions/ISHandcraftAction"
require "TimedActions/ISEquipWeaponAction"
require "TimedActions/ISUnequipAction"
require "TimedActions/ISEquipHeavyItem"

local UNLIT = {
    ["Homespun.HS_TallowTorchLit"] = "Homespun.HS_TallowTorch",
    ["Homespun.HS_TallowCandleLit"] = "Homespun.HS_TallowCandle",
    ["Homespun.HS_ClayOilLampLit"] = "Homespun.HS_ClayOilLamp",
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
    -- para o chao (arrastar para o chao ou "Largar"): troca pela versao apagada no inventario antes de largar,
    -- tirando da mao se estiver equipada; o vanilla larga o item que recebe como esta
    local floorType = item and UNLIT[item:getFullType()]
    if floorType and destContainer and destContainer:getType() == "floor" and character
            and srcContainer == character:getInventory() and srcContainer:contains(item) then
        if character:isEquipped(item) then
            character:removeFromHands(item)
            if isServer() then sendEquip(character) end
        end
        local unlit = unlitCopy(item, floorType)
        srcContainer:AddItem(unlit)
        sendAddItemToContainer(srcContainer, unlit)
        srcContainer:Remove(item)
        sendRemoveItemFromContainer(srcContainer, item)
        item = unlit
    end

    local result = originalTransfer(self, character, item, srcContainer, destContainer, dropSquare)
    local unlitType = result and UNLIT[result:getFullType()]
    -- dentro de recipientes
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

-- Tocha e lamparina acesas so existem na mao. Uma receita que equipa o item aceso na mao (EquipSecondary) tira dali
-- o que estava nela sem apagar (ex.: acender a lamparina com a tocha solta a tocha acesa no inventario).
-- Depois de cada receita, apaga as que ficaram fora da mao, menos o item que a propria receita acabou de criar
-- (o equipar da saida pode vir depois).
local HAND_ONLY = { "Homespun.HS_TallowTorchLit", "Homespun.HS_ClayOilLampLit" }

-- Carga no fim. A tocha e a vela somem, como a vela vanilla. A lamparina vira a apagada vazia e continua na mesma
-- mao, pronta para recarregar. O motor ja tira itens drenaveis zerados sozinho, mas a tocha acesa chegou a ficar
-- no inventario com carga zero, sem poder apagar nem largar.
local BURN_AWAY = { "Homespun.HS_TallowTorchLit", "Homespun.HS_TallowTorch", "Homespun.HS_TallowCandleLit", "Homespun.HS_TallowCandle" }

local function burnOut(character)
    local inv = character:getInventory()
    local handsChanged = false
    for _, fullType in ipairs(BURN_AWAY) do
        local items = inv:getItemsFromFullType(fullType)
        for i = items:size() - 1, 0, -1 do
            local item = items:get(i)
            if item:getCurrentUses() <= 0 then
                if character:isEquipped(item) then
                    character:removeFromHands(item)
                    handsChanged = true
                end
                inv:Remove(item)
                sendRemoveItemFromContainer(inv, item)
            end
        end
    end
    local lamps = inv:getItemsFromFullType("Homespun.HS_ClayOilLampLit")
    for i = lamps:size() - 1, 0, -1 do
        local lit = lamps:get(i)
        if lit:getCurrentUses() <= 0 then
            local unlit = unlitCopy(lit, "Homespun.HS_ClayOilLamp")
            inv:AddItem(unlit)
            sendAddItemToContainer(inv, unlit)
            if character:getPrimaryHandItem() == lit then
                character:setPrimaryHandItem(unlit)
                handsChanged = true
            end
            if character:getSecondaryHandItem() == lit then
                character:setSecondaryHandItem(unlit)
                handsChanged = true
            end
            inv:Remove(lit)
            sendRemoveItemFromContainer(inv, lit)
        end
    end
    if handsChanged and isServer() then sendEquip(character) end
end

local function extinguishLoose(character, created)
    burnOut(character)
    local inv = character:getInventory()
    for _, fullType in ipairs(HAND_ONLY) do
        local items = inv:getItemsFromFullType(fullType)
        for i = 0, items:size() - 1 do
            local lit = items:get(i)
            if not character:isEquipped(lit) and not created[lit:getID()] then
                local unlit = unlitCopy(lit, UNLIT[fullType])
                inv:AddItem(unlit)
                sendAddItemToContainer(inv, unlit)
                inv:Remove(lit)
                sendRemoveItemFromContainer(inv, lit)
            end
        end
    end
end

local originalPerformRecipe = ISHandcraftAction.performRecipe
function ISHandcraftAction:performRecipe()
    originalPerformRecipe(self)
    local ok, err = pcall(function()
        local created = {}
        local data = self.logic and self.logic:getRecipeData()
        local items = data and data:getAllCreatedItems()
        if items then
            for i = 0, items:size() - 1 do created[items:get(i):getID()] = true end
        end
        extinguishLoose(self.character, created)
    end)
    if not ok then print("[Homespun] extinguishLoose: ERRO " .. tostring(err)) end
end

-- Acoes que trocam o que esta na mao (equipar outra ferramenta, como a pa ao cavar uma cova, desequipar, pegar
-- item pesado) tiram a tocha ou a lamparina da mao sem passar pelo apagar do menu de contexto.
local function extinguishAfter(class)
    local original = class.complete
    class.complete = function(self)
        local result = original(self)
        if self.character then extinguishLoose(self.character, {}) end
        return result
    end
end
extinguishAfter(ISEquipWeaponAction)
extinguishAfter(ISUnequipAction)
extinguishAfter(ISEquipHeavyItem)

-- Rede de seguranca para outros caminhos que tiram o item da mao: a cada minuto de jogo, no servidor
-- (ou no jogo solo), apaga a tocha e a lamparina acesas que estejam no inventario fora da mao e trata as que
-- ficaram sem carga.
local function sweepPlayers()
    if isClient() then return end
    if isServer() then
        local players = getOnlinePlayers()
        for i = 0, players:size() - 1 do extinguishLoose(players:get(i), {}) end
    else
        for i = 0, getNumActivePlayers() - 1 do
            local player = getSpecificPlayer(i)
            if player and not player:isDead() then extinguishLoose(player, {}) end
        end
    end
end
Events.EveryOneMinute.Add(sweepPlayers)
