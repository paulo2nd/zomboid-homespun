-- Acender a tocha improvisada por friccao (tabua furada + galho), com as mesmas regras do jogo (Paulo, 2026-12-05).
-- Herda a acao vanilla ISBBQLightFromKindle (lareira/churrasqueira por friccao): duracao 1500, nada nos primeiros
-- 20%, mesma sorte para acender e para quebrar o galho, cansaco, animacao e som. So troca o alvo: em vez de ligar a
-- churrasqueira, troca a tocha apagada pela acesa e equipa na mao. Valem os tracos dos dois alvos vanilla
-- (Conhecimento da Natureza e Escoteiro na fogueira, Mateiro na churrasqueira).
-- Shared: em multiplayer a sorte roda no servidor (animEvent CheckLit), como na acao vanilla.

require "TimedActions/ISBBQLightFromKindle"

HS_LightTorchFromKindle = ISBBQLightFromKindle:derive("HS_LightTorchFromKindle")

-- apagado -> aceso: tocha improvisada e lamparina de barro (Paulo, 2026-12-06)
HS_FRICTION_LIT = {
    ["Homespun.HS_TallowTorch"] = "Homespun.HS_TallowTorchLit",
    ["Homespun.HS_ClayOilLamp"] = "Homespun.HS_ClayOilLampLit",
}

local function has(inv, item)
    if not item then return false end
    if isClient() then return inv:containsID(item:getID()) end
    return inv:contains(item)
end

function HS_LightTorchFromKindle:isValid()
    local inv = self.character:getInventory()
    return self.torch and HS_FRICTION_LIT[self.torch:getFullType()] and has(inv, self.torch)
        and has(inv, self.item) and has(inv, self.plank)
        and self.character:getStats():isAboveMinimum(CharacterStat.ENDURANCE)
end

function HS_LightTorchFromKindle:waitToStart()
    return false
end

-- troca a tocha apagada pela acesa, com a mesma carga, condicao e favorito, e equipa na mao secundaria
function HS_LightTorchFromKindle:lightTorch()
    local inv, old = self.character:getInventory(), self.torch
    if not old or not inv:contains(old) then return end
    local lit = instanceItem(HS_FRICTION_LIT[old:getFullType()])
    lit:setUsedDelta(old:getCurrentUsesFloat())
    lit:setCondition(old:getCondition())
    lit:setFavorite(old:isFavorite())
    self.character:removeFromHands(old)
    inv:Remove(old)
    sendRemoveItemFromContainer(inv, old)
    inv:AddItem(lit)
    sendAddItemToContainer(inv, lit)
    lit:setActivated(true)
    self.character:setSecondaryHandItem(lit)
    self.torch = nil
    if isServer() then
        sendEquip(self.character)
        syncItemActivated(self.character, lit)
    end
end

-- quebra o galho, como na acao vanilla
function HS_LightTorchFromKindle:breakStick()
    local inv = self.character:getInventory()
    inv:Remove(self.item)
    sendRemoveItemFromContainer(inv, self.item)
    self.item = nil
end

-- single player: sorte a cada tick (copia de ISBBQLightFromKindle:update com o alvo trocado)
function HS_LightTorchFromKindle:update()
    if self.item then self.item:setJobDelta(self:getJobDelta()) end
    self.plank:setJobDelta(self:getJobDelta())
    self.character:getStats():remove(CharacterStat.ENDURANCE, 0.0001 * getGameTime():getMultiplier())
    if isClient() or isServer() then return end -- multiplayer: o servidor sorteia em animEvent
    if self:getJobDelta() < 0.2 then return end
    if ZombRand(self.trained and 150 or 300) == 0 then
        self:lightTorch()
        self:forceComplete()
    elseif ZombRand(self.trained and 450 or 300) == 0 then
        self:breakStick()
        self.character:playSound("BreakWoodItem")
        self:forceComplete()
    end
end

-- multiplayer: o servidor sorteia a cada 100 ms (copia de ISBBQLightFromKindle:animEvent com o alvo trocado)
function HS_LightTorchFromKindle:animEvent(event, parameter)
    if isServer() then
        if event ~= "CheckLit" or self.netAction:getProgress() < 0.2 then return end
        if ZombRand(self.trained and 15 or 30) == 0 then
            self:lightTorch()
            self.netAction:forceComplete()
        elseif ZombRand(self.trained and 45 or 30) == 0 then
            self:breakStick()
            sendPlaySound("BreakWoodItem", false, self.character)
            self.netAction:forceComplete()
        end
    elseif event == "PlayNotchedPlankSound" then
        self.character:playSound(parameter or "MakeFireNotchedPlank")
    end
end

function HS_LightTorchFromKindle:start()
    if isClient() then
        local inv = self.character:getInventory()
        self.item = inv:getItemById(self.item:getID())
        self.plank = inv:getItemById(self.plank:getID())
        self.torch = inv:getItemById(self.torch:getID())
    end
    local job = getText("ContextMenu_HS_LightTorchFriction")
    self.item:setJobType(job)
    self.item:setJobDelta(0.0)
    self.plank:setJobType(job)
    self.plank:setJobDelta(0.0)
    self:setActionAnim("LightFire_KnotchedPlank_Stood")
    self:setOverrideHandModels("TreeBranchCrafting")
end

function HS_LightTorchFromKindle:new(character, plank, item, torch)
    local o = ISBBQLightFromKindle.new(self, character, plank, item, nil)
    o.torch = torch
    o.trained = character:hasTrait(CharacterTrait.WILDERNESS_KNOWLEDGE) or character:hasTrait(CharacterTrait.SCOUT)
        or character:hasTrait(CharacterTrait.OUTDOORSMAN)
    return o
end
