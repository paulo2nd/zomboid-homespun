-- GERADO por scripts/gen_pegs.py a partir de vanilla-ref. Nao editar a mao.
-- 15 craftRecipes e 46 construcoes vanilla: a linha de prego passa a aceitar cavilha.
-- Por que Lua: redeclarar em script soma os inputs (craftRecipe) ou da "Tile duplicate" (entity).
-- Fica em shared/ porque no B42 o craft e validado no servidor.

-- id = { linhas de input esperadas, { {indice0, qtd, item vanilla, item Homespun}, ... }, novo bloco inputs }
local RECIPES = {
    MakeOilPress = { 4, { {3, 1, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[            item 1 tags[base:hammer] mode:keep flags[MayDegradeVeryLight],
            item 1 tags[base:saw;base:smallsaw;base:crudesaw] mode:keep flags[MayDegradeLight;Prop1],
            item 1 [Base.Plank] flags[Prop2],
            item 1 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    MakeWoodenToolbox = { 6, { {5, 1, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[            item 1 tags[base:hammer] mode:keep flags[MayDegradeVeryLight],
            item 1 tags[base:saw;base:smallsaw;base:crudesaw] mode:keep flags[MayDegradeLight;Prop1],
            item 1 tags[base:drillwood;base:drillmetal;base:drillwoodpoor] mode:keep flags[MayDegradeLight],
            item 2 [Base.Plank] flags[Prop2],
            item 1 [Base.WoodenStick2;Base.Handle],
            item 1 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    MakeWoodenBlacksmithAnvilMold = { 4, { {3, 1, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[            item 1 tags[base:hammer] mode:keep flags[MayDegradeVeryLight],
            item 1 tags[base:saw;base:smallsaw;base:crudesaw] mode:keep flags[MayDegradeLight;Prop1],
            item 4 [Base.Plank] flags[Prop2],
            item 1 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    MakeWoodenIngotCastMold = { 4, { {3, 1, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[            item 1 tags[base:hammer] mode:keep flags[MayDegradeVeryLight],
            item 1 tags[base:saw;base:smallsaw;base:crudesaw] mode:keep flags[MayDegradeLight;Prop1],
            item 1 [Base.Plank] flags[Prop2],
            item 1 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    MakeWoodenBarCastMold = { 4, { {3, 1, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[            item 1 tags[base:hammer] mode:keep flags[MayDegradeVeryLight],
            item 1 tags[base:saw;base:smallsaw;base:crudesaw] mode:keep flags[MayDegradeLight;Prop1],
            item 1 [Base.Plank] flags[Prop2],
            item 1 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    MakeWoodenCrudeBenchVisePartsMold = { 4, { {3, 1, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[            item 1 tags[base:hammer] mode:keep flags[MayDegradeVeryLight],
            item 1 tags[base:saw;base:smallsaw;base:crudesaw] mode:keep flags[MayDegradeLight;Prop1],
            item 2 [Base.Plank] flags[Prop2],
            item 1 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    MakeWoodenShingleMold = { 4, { {3, 1, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[            item 1 tags[base:hammer] mode:keep flags[MayDegradeVeryLight],
            item 1 tags[base:saw;base:smallsaw;base:crudesaw] mode:keep flags[MayDegradeLight;Prop1],
            item 1 [Base.Plank] flags[Prop2],
            item 1 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    MakeWoodenTileMold = { 4, { {3, 1, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[            item 1 tags[base:hammer] mode:keep flags[MayDegradeVeryLight],
            item 1 tags[base:saw;base:smallsaw;base:crudesaw] mode:keep flags[MayDegradeLight;Prop1],
            item 1 [Base.Plank] flags[Prop2],
            item 1 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    MakeWoodenBucket = { 7, { {3, 4, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[            item 1 tags[base:hammer] mode:keep flags[MayDegradeVeryLight],
            item 1 tags[base:saw;base:smallsaw;base:crudesaw] mode:keep flags[MayDegradeLight;Prop1],
            item 4 [Base.Plank] flags[Prop2],
            item 4 [Homespun.HS_WoodenPeg;Base.Nails],
            item 1 [Base.Wire],
            item 1 [Base.SmallHandle],
            item 2 [Base.IronBandSmall],]==] },
    MakeLargeBellows = { 6, { {3, 2, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[            item 1 tags[base:hammer] mode:keep flags[MayDegradeVeryLight],
            item 1 tags[base:saw;base:smallsaw;base:crudesaw] mode:keep flags[MayDegradeLight;Prop1],
            item 2 [Base.Plank] flags[Prop2],
            item 2 [Homespun.HS_WoodenPeg;Base.Nails],
            item 2 [Base.Handle],
            item 1 tags[base:leathercrudetannedmedium],]==] },
    MakeBrickMold = { 4, { {3, 1, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[            item 1 tags[base:saw;base:smallsaw;base:crudesaw] mode:keep flags[MayDegradeLight;Prop1],
            item 1 tags[base:hammer] mode:keep flags[MayDegradeVeryLight],
            item 1 [Base.Plank] flags[Prop2],
            item 1 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    MakeShingleMold = { 4, { {3, 1, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[            item 1 tags[base:saw;base:smallsaw;base:crudesaw] mode:keep flags[MayDegradeLight;Prop1],
            item 1 tags[base:hammer] mode:keep flags[MayDegradeVeryLight],
            item 1 [Base.Plank] flags[Prop2],
            item 1 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    MakeTileMold = { 4, { {3, 1, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[            item 1 tags[base:saw;base:smallsaw;base:crudesaw] mode:keep flags[MayDegradeLight;Prop1],
            item 1 tags[base:hammer] mode:keep flags[MayDegradeVeryLight],
            item 1 [Base.Plank] flags[Prop2],
            item 1 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    MakeWoodenBoxTrap = { 4, { {3, 5, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[            item 1 tags[base:saw;base:smallsaw;base:crudesaw] mode:keep flags[MayDegradeLight;Prop1],
            item 1 tags[base:hammer] mode:keep flags[MayDegradeVeryLight],
            item 3 [Base.Plank] flags[Prop2],
            item 5 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    MakeTrapBox = { 4, { {3, 7, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[            item 1 tags[base:saw;base:smallsaw;base:crudesaw] mode:keep flags[MayDegradeLight;Prop1],
            item 1 tags[base:hammer] mode:keep flags[MayDegradeVeryLight],
            item 4 [Base.Plank] flags[Prop2],
            item 7 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
}

local ENTITIES = {
    Drying_Rack = { 5, { {4, 2, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 6 [Base.LongStick],
                item 8 [Base.Twine],
                item 1 tags[base:hammer] mode:keep flags[MayDegradeVeryLight],
                item 1 tags[base:crudesaw;base:saw] mode:keep flags[MayDegradeLight],
                item 2 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    Herb_Drying_Rack = { 6, { {5, 2, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 4 [Base.LongStick],
                item 4 [Base.Twine],
                item 1 tags[base:hammer] mode:keep flags[MayDegradeVeryLight],
                item 1 tags[base:crudesaw;base:saw] mode:keep flags[MayDegradeLight],
                item 1 tags[base:drillwood;base:drillmetal;base:drillwoodpoor] mode:keep flags[MayDegradeLight],
                item 2 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    HeckleComb = { 4, { {3, 8, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 1 tags[base:saw;base:crudesaw] mode:keep flags[MayDegradeLight],
                item 4 [Base.Plank],
                item 8 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    RippleComb = { 4, { {3, 8, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 1 tags[base:saw;base:crudesaw] mode:keep flags[MayDegradeLight],
                item 4 [Base.Plank],
                item 8 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    ScutchingBoard = { 4, { {3, 4, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 1 tags[base:saw;base:crudesaw] mode:keep flags[MayDegradeLight],
                item 2 [Base.Plank],
                item 4 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    ButcherHook = { 4, { {2, 2, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 2 [Base.Plank],
                item 2 [Homespun.HS_WoodenPeg;Base.Nails],
                item 1 [Base.LargeHook],]==] },
    ChurnBucket = { 3, { {2, 2, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 2 [Base.Plank],
                item 2 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    ChickenHutch = { 3, { {2, 5, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 5 [Base.Plank],
                item 5 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    ChickenHutch2 = { 3, { {2, 5, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 5 [Base.Plank],
                item 5 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    FeedingTroughDouble = { 3, { {2, 2, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 4 [Base.Plank],
                item 2 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    FeedingTroughSimple = { 3, { {2, 2, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 2 [Base.Plank],
                item 2 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    SofteningBeam = { 3, { {2, 2, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 2 [Base.Plank],
                item 2 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    TanninBarrel = { 3, { {2, 2, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 2 [Base.Plank],
                item 2 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    DryingRackLarge = { 5, { {4, 2, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 6 [Base.LongStick],
                item 8 [Base.Twine],
                item 1 tags[base:hammer] mode:keep flags[MayDegradeVeryLight],
                item 1 tags[base:saw;base:smallsaw;base:crudesaw] mode:keep flags[MayDegradeLight],
                item 2 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    DryingRackMedium = { 5, { {4, 2, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 6 [Base.LongStick],
                item 8 [Base.Twine],
                item 1 tags[base:hammer] mode:keep flags[MayDegradeVeryLight],
                item 1 tags[base:saw;base:smallsaw;base:crudesaw] mode:keep flags[MayDegradeLight],
                item 2 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    DryingRackSmall = { 5, { {4, 1, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 4 [Base.LongStick],
                item 4 [Base.Twine],
                item 1 tags[base:hammer] mode:keep flags[MayDegradeVeryLight],
                item 1 tags[base:saw;base:smallsaw;base:crudesaw] mode:keep flags[MayDegradeLight],
                item 1 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    BarricadePlanks = { 3, { {2, 1, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight;DontRecordInput],
                item 1 [Base.Plank],
                item 1 [Homespun.HS_WoodenPeg;Base.Nails] flags[DontRecordInput],]==] },
    Grindstone = { 4, { {2, 4, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 4 [Base.Plank],
                item 4 [Homespun.HS_WoodenPeg;Base.Nails],
                item 1 [Base.StoneWheel],]==] },
    Wood_BarElement_Lvl1 = { 3, { {2, 4, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 4 [Base.Plank],
                item 4 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    Wood_BarElementCorner_Lvl1 = { 3, { {2, 4, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 4 [Base.Plank],
                item 4 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    Wood_Bookcase_Lvl1 = { 3, { {2, 4, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 4 [Base.Plank],
                item 4 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    Wood_BookcaseSmall_Lvl1 = { 3, { {2, 2, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 2 [Base.Plank],
                item 2 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    Wood_Chair_Lvl1 = { 3, { {2, 2, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 2 [Base.Plank],
                item 2 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    Wood_Crate_Lvl1 = { 3, { {2, 4, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 4 [Base.Plank],
                item 4 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    Wood_Shelves_Lvl1 = { 3, { {2, 2, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 1 [Base.Plank],
                item 2 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    Wood_ShelvesDouble_Lvl1 = { 3, { {2, 4, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 2 [Base.Plank],
                item 4 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    Wood_TableLvl1 = { 3, { {2, 4, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 4 [Base.Plank],
                item 4 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    Wood_TableDrawerLvl1 = { 3, { {2, 4, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 4 [Base.Plank],
                item 4 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    Wood_TableSmall_Lvl1 = { 3, { {2, 2, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 2 [Base.Plank],
                item 2 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    ComposterShoddy = { 3, { {2, 4, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 4 [Base.Plank],
                item 4 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    RainCollector = { 4, { {2, 4, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 4 [Base.Plank],
                item 4 [Homespun.HS_WoodenPeg;Base.Nails],
                item 4 tags[base:garbagebag],]==] },
    RainCollector_Tarp = { 4, { {2, 4, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 4 [Base.Plank],
                item 4 [Homespun.HS_WoodenPeg;Base.Nails],
                item 1 [Base.Tarp],]==] },
    WoodCross = { 3, { {2, 2, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 2 [Base.Plank],
                item 2 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    WoodLampPillar = { 5, { {2, 4, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 1 [Base.Log],
                item 4 [Homespun.HS_WoodenPeg;Base.Nails],
                item 1 [Base.Rope],
                item 1 tags[base:flashlightpillar] mode:destroy,]==] },
    WoodSign = { 3, { {2, 3, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 3 [Base.Plank],
                item 3 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    Hand_Press = { 3, { {2, 4, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 4 [Base.Plank],
                item 4 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    Pottery_Wheel = { 5, { {2, 4, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 4 [Base.Plank],
                item 4 [Homespun.HS_WoodenPeg;Base.Nails],
                item 1 [Base.StoneWheel],
                item 1 [Base.StoneWheelSmall],]==] },
    WoodDoorFrameLvl1 = { 3, { {2, 4, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 4 [Base.Plank],
                item 4 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    WoodFenceGate = { 5, { {2, 4, "Base.Nails", "Homespun.HS_WoodenPeg"}, {3, 2, "Base.Hinge", "Homespun.HS_LeatherHinge"}, {4, 1, "Base.Doorknob", "Homespun.HS_WoodenHandle"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 4 [Base.Plank],
                item 4 [Homespun.HS_WoodenPeg;Base.Nails],
                item 2 [Homespun.HS_LeatherHinge;Base.Hinge],
                item 1 [Base.Doorknob;Homespun.HS_WoodenHandle],]==] },
    WoodFenceLvl1 = { 3, { {2, 2, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 2 [Base.Plank],
                item 2 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    WoodFloorLvl1 = { 3, { {2, 1, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 1 [Base.Plank],
                item 1 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    WoodenWallLvl1 = { 3, { {2, 4, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 2 [Base.Plank],
                item 4 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    WoodenWindowFrameLvl1 = { 3, { {2, 4, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 2 [Base.Plank],
                item 4 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    WoodenDoorLvl1 = { 5, { {2, 4, "Base.Nails", "Homespun.HS_WoodenPeg"}, {3, 2, "Base.Hinge", "Homespun.HS_LeatherHinge"}, {4, 1, "Base.Doorknob", "Homespun.HS_WoodenHandle"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 4 [Base.Plank],
                item 4 [Homespun.HS_WoodenPeg;Base.Nails],
                item 2 [Homespun.HS_LeatherHinge;Base.Hinge],
                item 1 [Base.Doorknob;Homespun.HS_WoodenHandle],]==] },
    WoodenPole = { 3, { {2, 1, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 1 [Base.Plank],
                item 1 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
    WoodenWallFrame = { 3, { {2, 2, "Base.Nails", "Homespun.HS_WoodenPeg"} }, [==[                item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],
                item 2 [Base.Plank],
                item 2 [Homespun.HS_WoodenPeg;Base.Nails],]==] },
}


local function itemNames(input)
    local names, list = {}, input:getPossibleInputItems()
    for i = 0, list:size() - 1 do names[#names + 1] = list:get(i):getFullName() end
    return names
end

-- "vanilla": igual ao esperado; "aplicada": ja aceita o item Homespun; "mudou": outro mod ou versao nova, nao mexer
local function state(recipe, count, lines)
    local inputs = recipe:getInputs()
    if inputs:size() ~= count then return "mudou" end
    local result = "vanilla"
    for _, n in ipairs(lines) do
        local input = inputs:get(n[1])
        if input:getAmount() ~= n[2] then return "mudou" end
        local names = itemNames(input)
        if #names == 2 and (names[1] == n[4] or names[2] == n[4]) then
            result = "aplicada"
        elseif not (#names == 1 and names[1] == n[3]) then
            return "mudou"
        end
    end
    return result
end

-- CraftRecipe de cada construcao, pelo mesmo caminho do vanilla (ISBuildIsoEntity.GetAllBuildableEntities).
-- A lista so existe depois que o mundo carrega (em OnGameBoot vem vazia).
local function entityRecipes()
    local byName, n, infos = {}, 0, SpriteConfigManager.GetObjectInfoList()
    for i = 0, infos:size() - 1 do
        local info = infos:get(i)
        if info:getScript() and info:getRecipe() then
            local name = info:getScript():getName():gsub("^Base%.", "")
            byName[name] = info:getRecipe():getCraftRecipe()
            n = n + 1
        end
    end
    return byName, n -- n em vez de next(): next nao existe no Lua do PZ (Kahlua)
end

local function apply(recipe, def)
    if not recipe then return "faltando" end
    local st = state(recipe, def[1], def[2])
    if st ~= "vanilla" then return st end
    local ok, err = pcall(function()
        recipe:getInputs():clear()
        recipe:setProp1(nil) -- apontavam para as linhas antigas: OnScriptsLoaded acusaria "Duplicate Prop1"
        recipe:setProp2(nil)
        recipe:Load(recipe:getName(), "{ inputs {\n" .. def[3] .. "\n} }")
        -- Load so le o texto; os itens de cada linha so sao resolvidos aqui. ScriptLoadMode nao e lido pelo Java, nil serve.
        recipe:OnScriptsLoaded(nil)
        recipe:OnPostWorldDictionaryInit()
    end)
    if not ok then
        print("[Homespun] ERRO ao aplicar cavilha em " .. recipe:getName() .. ": " .. tostring(err))
        return "erro"
    end
    return "ok"
end

local function applyAll(when)
    local count, skipped = {}, {}
    local function run(list, getRecipe)
        for id, def in pairs(list) do
            local st = apply(getRecipe(id), def)
            count[st] = (count[st] or 0) + 1
            if st == "mudou" or st == "faltando" then skipped[#skipped + 1] = id .. " (" .. st .. ")" end
        end
    end
    run(RECIPES, function(id) return getScriptManager():getCraftRecipe(id) end)
    local entities, loaded = entityRecipes()
    if loaded > 0 then run(ENTITIES, function(id) return entities[id] end) end
    print(string.format("[Homespun] cavilha (%s): ok=%d ja=%d erro=%d pulada=%d construcoes_no_jogo=%d",
        when, count.ok or 0, count.aplicada or 0, count.erro or 0, #skipped, loaded))
    if #skipped > 0 then print("[Homespun] puladas: " .. table.concat(skipped, ", ")) end
end

-- clear + Load e idempotente (state() pula o que ja foi aplicado). Repete depois do boot por seguranca:
-- o jogo pode recarregar os scripts ao entrar num save ou servidor.
Events.OnGameBoot.Add(function() applyAll("OnGameBoot") end)
Events.OnGameStart.Add(function() applyAll("OnGameStart") end)
Events.OnServerStarted.Add(function() applyAll("OnServerStarted") end)
