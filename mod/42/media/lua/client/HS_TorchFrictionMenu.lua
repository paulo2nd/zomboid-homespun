-- Botao direito na tocha improvisada ou lamparina de barro apagada: "Acender por friccao", com tabua furada e galho, como o
-- "Acender fogo" vanilla (ISCampingMenu). A acao fica em shared/HS_TorchFriction.lua.

require "Camping/ISCampingMenu"

local function onLight(playerObj, torch, plank, stick)
    local plankCont, stickCont = plank:getContainer(), stick:getContainer()
    for _, it in ipairs({ torch, plank, stick }) do ISCampingMenu.toPlayerInventory(playerObj, it) end
    ISTimedActionQueue.add(HS_LightTorchFromKindle:new(playerObj, plank, stick, torch))
    -- a tocha acesa vai para a mao; tabua e galho voltam de onde vieram, como no vanilla
    ISCraftingUI.ReturnItemToContainer(playerObj, stick, stickCont)
    ISCraftingUI.ReturnItemToContainer(playerObj, plank, plankCont)
end

Events.OnFillInventoryObjectContextMenu.Add(function(player, context, items)
    local torch
    for _, v in ipairs(items) do
        local it = type(v) == "table" and v.items and v.items[1] or v
        if instanceof(it, "InventoryItem") and HS_FRICTION_LIT[it:getFullType()] then torch = it break end
    end
    if not torch or torch:getCurrentUsesFloat() <= 0 then return end

    local playerObj = getSpecificPlayer(player)
    local fuel = ISCampingMenu.getNearbyFuelInfo(playerObj)
    if not fuel.percedWood then return end
    local stick = fuel.stick or fuel.branch
    local tired = playerObj:getStats():get(CharacterStat.ENDURANCE) <= 0

    local option = context:addOption(getText("ContextMenu_HS_LightTorchFriction"), playerObj, onLight, torch, fuel.percedWood, stick)
    option.itemForTexture = fuel.percedWood
    if not stick or tired then
        option.notAvailable = true
        local tip = {}
        if tired then tip[#tip + 1] = getText("Tooltip_lightFireNoEndurance") end
        if not stick then tip[#tip + 1] = getText("Tooltip_lightFireNoStick") end
        option.toolTip = ISWorldObjectContextMenu.addToolTip()
        option.toolTip:setName(fuel.percedWood:getName())
        option.toolTip.description = table.concat(tip, " <LINE> ")
    end
end)
