-- Gordura animal no esquartejamento (ficha 06). So acrescenta uma parte as tabelas vanilla
-- (shared/Definitions/animal/AnimalPartsDefinitions.lua), sem trocar arquivo do jogo.
-- Fica em shared/ porque o esquartejamento roda no servidor no B42.

require "Definitions/animal/AnimalPartsDefinitions"

local FAT = "Homespun.HS_AnimalFat"

-- prefixo do nome do animal -> min, max. Galinha, rato e camundongo ficam sem.
-- Base pequena: o jogo multiplica por ~2.8 x tamanho x rendimento x pericia (ButcheringUtil.lua).
local AMOUNTS = {
    { "cowcalf", 0, 1 }, { "cow", 1, 2 }, { "bull", 1, 2 },
    { "piglet", 0, 1 }, { "sow", 1, 3 }, { "boar", 1, 3 },
    { "lamb", 0, 1 }, { "ewe", 1, 2 }, { "ram", 1, 2 },
    { "fawn", 0, 1 }, { "doe", 1, 2 }, { "buck", 1, 2 },
    { "raccoon", 0, 1 },
    { "rab", 0, 1 },
    { "turkey", 0, 1 }, { "gobbler", 0, 1 },
}

local function amountFor(name)
    for _, a in ipairs(AMOUNTS) do
        if string.sub(name, 1, #a[1]) == a[1] then return a[2], a[3] end
    end
end

local done = {} -- varias racas dividem a mesma tabela parts (ex.: cowparts); inserir uma vez so
for name, def in pairs(AnimalPartsDefinitions.animals) do
    local min, max = amountFor(name)
    if min and def.parts and not done[def.parts] then
        done[def.parts] = true
        table.insert(def.parts, { item = FAT, minNb = min, maxNb = max })
    end
end
