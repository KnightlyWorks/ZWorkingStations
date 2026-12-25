BGC = BGC or {}

-- Реестр станков. Новый станок = запись здесь + скрипт в media/scripts.
--   sprites: тайлы станка на карте
--   tags:    то же, что в CraftBench { Recipes = ... }, но без запятой
--   power:   открывать только при электричестве
--   lmb:     свой обработчик ЛКМ (нужен, когда у объекта нет SpriteConfig)
BGC.stations = {
    benchGrinder = {
        sprites = { "industry_04_20", "industry_04_21", "industry_04_22", "industry_04_23" },
        tags = "Grindstone;BGC_BenchGrinder",
        power = true,
        lmb = true,
    },
    drillPress = {
        sprites = { "industry_02_268", "industry_02_269", "industry_02_270", "industry_02_271" },
        tags = "StandingDrillPress",
        power = true,
        lmb = false,
    },
}
