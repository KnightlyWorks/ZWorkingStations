# BenchGrinderCraft: заметки

25.12.2026 · PZ build 42 · подход **Vanilla++**: оживляем и дополняем станки, для которых уже есть ванильные тайлы.

## Статус

| Что | Состояние |
|---|---|
| Точильный станок: ПКМ, ЛКМ, питание, заточка клинка | работает |
| 3 костяных рецепта на точиле | работает |
| Сверлильный станок (8 ванильных рецептов) | работает |
| Копии 48 рецептов с ручной дрелью | **генератор готов, в игре не проверено** |

## Станки

| | Точильный | Сверлильный |
|---|---|---|
| Спрайты | `industry_04_20`..`23` | `industry_02_268`..`271` |
| Свойства тайла | `IsMoveAble` + `CustomItem` | переноса и названия нет |
| Компоненты | на предмете `Mov_BenchGrinder` | `entity` + `SpriteConfig` |
| Теги | `Grindstone;BGC_BenchGrinder` | `StandingDrillPress` |
| ЛКМ | свой обработчик | ванильный |

## Структура (`~/dev/BenchGrinderCraft_main`)

```
mods/BenchGrinderCraft/42/media/
  lua/shared/BGC_Stations.lua       реестр станков
  lua/client/BGC_Core.lua           питание, обновление тегов, ЛКМ
  lua/shared/Translate/             названия
  scripts/bench_grinder.txt
  scripts/drill_press.txt
  scripts/bgc_recipes.txt           костяные
  scripts/bgc_drill_recipes.txt     генерируется, руками не править
tools/  sync_mod.py, strip_lua.py, gen_drill_recipes.py
```

```bash
python3 tools/gen_drill_recipes.py --game "$DIR"   # после патча игры
python3 tools/sync_mod.py [--dry-run] [--release]
```

Новый станок: запись в `BGC_Stations.lua` + скрипт в `scripts/`.

## Грабли

- `CraftBench` сохраняет теги в сейв: обновляем через `setRecipeTagQuery`.
- Тайл с `CustomItem`: `entity` игнорируется, компоненты нужны на предмете.
- ЛКМ в ваниле работает только при наличии `SpriteConfig`.
- Если игра добавит свою `entity` на наши спрайты, будет `Sprite is duplicate`.
- Правки только в `~/dev`: sync удаляет лишнее в `~/Zomboid/mods`.

## Проверить

- генератор: 48 рецептов, анимации, `MetaRecipe` у изучаемых;
- уже посещённые локации в старом сейве (сверлильный);
- мультиплеер;
- отключение света при открытом окне.

## Отложено

- перенос сверлильного (вес ~40, гаечный ключ);
- иконки, названия, порядок загрузки;
- другие станки (по ходу).

## Чужие моды

- [Drill Press Fix B42](https://github.com/wink-/project-zomboid-drill-press-fix): чинит тот же тайл, GitHub, под 42.21, без лицензии.
- [B42] Machinery: свои строящиеся станки; по сохранённой странице удалён из Workshop.
