-- Pente de osso afiado para tosquia (Paulo, 2026-12-06). A tosquia e do proprio jogo (o item tem base:shear);
-- aqui so entram o que o jogo nao faz:
--   * 2,5x mais demorado que a tesoura manual (timePerLiter da ISShearAnimal);
--   * exige Cuidado com Animais (Perks.Husbandry) 3. O menu mostra a opcao desabilitada (client/HS_ShearingCombMenu.lua);
--     o isValid barra tambem no servidor.
-- A perda de condicao e a trava de pente quebrado ja vem do jogo (IsoAnimal.shearAnimal com ConditionLowerStandard).
-- Shared: em multiplayer o servidor recria a acao com :new, entao o tempo e a trava valem nos dois lados.

require "TimedActions/Animals/ISShearAnimal"

HS_ShearingComb = {
    TYPE = "Homespun.HS_BoneShearingComb",
    SKILL = 3,
    SLOWER = 2.5,
}

function HS_ShearingComb.isComb(item)
    return item ~= nil and item:getFullType() == HS_ShearingComb.TYPE
end

function HS_ShearingComb.canUse(character, item)
    return not HS_ShearingComb.isComb(item) or character:getPerkLevel(Perks.Husbandry) >= HS_ShearingComb.SKILL
end

local vanillaNew = ISShearAnimal.new
function ISShearAnimal:new(character, animal, shear)
    local o = vanillaNew(self, character, animal, shear)
    if HS_ShearingComb.isComb(shear) then
        o.timePerLiter = o.timePerLiter * HS_ShearingComb.SLOWER
        o.maxTime = o:getDuration()
    end
    return o
end

local vanillaIsValid = ISShearAnimal.isValid
function ISShearAnimal:isValid()
    return HS_ShearingComb.canUse(self.character, self.shear) and vanillaIsValid(self)
end
