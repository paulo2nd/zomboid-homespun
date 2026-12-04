-- Gordura animal no esquartejamento (ficha 06). So acrescenta uma parte as tabelas vanilla
-- (shared/Definitions/animal/AnimalPartsDefinitions.lua), sem trocar arquivo do jogo.
-- Fica em shared/ porque o esquartejamento roda no servidor no B42.

require "Definitions/animal/AnimalPartsDefinitions"

local FAT = "Homespun.HS_AnimalFat"

-- prefixo do nome do animal -> min, max.
-- Base pequena: o jogo multiplica por ~2.8 x tamanho x rendimento x pericia (ButcheringUtil.lua).
-- Escala (Paulo, 2026-12-04): baseada na gordura (Lipids) da carne que cada animal rende no vanilla,
-- dividida pelos 100 de Lipids de uma HS_AnimalFat. 0,3-0,9 -> 0 a 1; 1,1 -> 1; 1,3 -> 1 a 2; 1,9-2,0 -> 2;
-- 2,7 -> 2 a 3; 3,9 -> 3 a 4. Abaixo de 0,3 (pintinho, rato, camundongo) sem gordura. Mais especifico primeiro.
local AMOUNTS = {
    { "raccoonkit", 0, 1 }, { "raccoon", 0, 1 },     -- 0,3 / 0,5
    { "rabkitten", 0, 1 }, { "rab", 1, 1 },           -- 0,6 / 1,1
    { "lamb", 0, 1 }, { "ewe", 1, 2 }, { "ram", 1, 2 }, -- 0,7 / 1,3
    { "turkey", 0, 1 }, { "gobbler", 0, 1 },          -- 0,8 (filhote rende igual ao adulto no vanilla)
    { "hen", 0, 1 }, { "cockerel", 0, 1 },            -- 0,7 (pintinho 0,08: abaixo de 0,3, sem gordura)
    { "piglet", 0, 1 }, { "sow", 2, 2 }, { "boar", 2, 2 }, -- 0,9 / 1,9
    { "fawn", 1, 2 }, { "doe", 2, 3 }, { "buck", 2, 3 }, -- 1,3 / 2,7
    { "cowcalf", 2, 2 }, { "cow", 3, 4 }, { "bull", 3, 4 }, -- 2,0 / 3,9
}

local function amountFor(name)
    for _, a in ipairs(AMOUNTS) do
        if string.sub(name, 1, #a[1]) == a[1] then return a[2], a[3] end
    end
end

local inserted = {}
local done = {} -- varias racas dividem a mesma tabela parts (ex.: cowparts); inserir uma vez so
for name, def in pairs(AnimalPartsDefinitions.animals) do
    local min, max = amountFor(name)
    if min and def.parts and not done[def.parts] then
        done[def.parts] = true
        local part = { item = FAT, minNb = min, maxNb = max, hsBaseMin = min, hsBaseMax = max }
        table.insert(def.parts, part)
        table.insert(inserted, part)
    end
end

-- Opcao de sandbox FatMultiplier (0,25x a 3x, padrao 1x). So e conhecida depois que o mundo carrega.
-- Sempre a partir da base, para rodar duas vezes sem acumular.
local function applyMultiplier()
    local sv = SandboxVars and SandboxVars.Homespun
    local mult = (sv and sv.FatMultiplier) or 1.0
    for _, part in ipairs(inserted) do
        part.minNb = part.hsBaseMin * mult
        part.maxNb = part.hsBaseMax * mult
    end
end
Events.OnGameStart.Add(applyMultiplier)
Events.OnServerStarted.Add(applyMultiplier)
