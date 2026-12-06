-- Pente de osso afiado: sem Cuidado com Animais 3, a opcao do pente em "Tosquiar" fica desabilitada com dica em
-- vermelho. Tesouras de metal continuam no mesmo submenu sem restricao (o jogo lista cada ferramenta separada).
-- Na roda de acoes (radial), que usa a primeira ferramenta achada, troca o pente por outra ferramenta se houver.

require "ISUI/Animal/ISAnimalContextMenu"

local function skillTip()
    local tip = ISWorldObjectContextMenu.addToolTip()
    tip.description = " <RGB:1,0.3,0.3> " .. getText("Tooltip_HS_ShearingCombSkill", getText("IGUI_perks_Husbandry"))
    return tip
end

-- percorre o menu e os submenus; a opcao de cada ferramenta e addOption(nome, animal, onShearAnimal, player, ferramenta)
local function lockCombOptions(menu, playerObj, seen)
    if not menu or seen[menu] then return end
    seen[menu] = true
    for _, opt in pairs(menu.options or {}) do
        if type(opt) == "table" then
            if opt.onSelect == AnimalContextMenu.onShearAnimal and not HS_ShearingComb.canUse(playerObj, opt.param2) then
                opt.notAvailable = true
                opt.toolTip = skillTip()
            end
            if opt.subOption then lockCombOptions(menu:getSubMenu(opt.subOption), playerObj, seen) end
        end
    end
end

local vanillaDoMenu = AnimalContextMenu.doMenu
AnimalContextMenu.doMenu = function(player, context, animal, test)
    local r = vanillaDoMenu(player, context, animal, test)
    if not test then lockCombOptions(context, getSpecificPlayer(player), {}) end
    return r
end

local vanillaOnShear = AnimalContextMenu.onShearAnimal
AnimalContextMenu.onShearAnimal = function(animal, chr, shear)
    if not HS_ShearingComb.canUse(chr, shear) then
        local tools = chr:getInventory():getAllTagRecurse(ItemTag.SHEAR, ArrayList.new())
        for i = 0, tools:size() - 1 do
            local t = tools:get(i)
            if not t:isBroken() and HS_ShearingComb.canUse(chr, t) then return vanillaOnShear(animal, chr, t) end
        end
        HaloTextHelper.addText(chr, getText("Tooltip_HS_ShearingCombSkill", getText("IGUI_perks_Husbandry")), HaloTextHelper.getColorRed())
        return
    end
    return vanillaOnShear(animal, chr, shear)
end
