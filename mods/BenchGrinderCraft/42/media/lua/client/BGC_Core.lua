BGC = BGC or {}

local bySprite = {}
for _, station in pairs(BGC.stations) do
    for _, sprite in ipairs(station.sprites) do
        bySprite[sprite] = station
    end
end

local function stationOf(object)
    local sprite = object and object:getSprite()
    return sprite and bySprite[sprite:getName()]
end

function BGC.canOpen(player, entity)
    local station = stationOf(entity)
    if not station then return false end

    -- станок из сейва хранит старый список тегов, обновляем его
    local bench = entity:getComponent(ComponentType.CraftBench)
    if bench then
        bench:setRecipeTagQuery(station.tags)
    end

    if station.power then
        return entity:checkObjectPowered()
    end
    return true
end

local function isWindowOpenFor(object)
    ISEntityUI.EnsurePlayers()
    local data = ISEntityUI.players[0]
    if not data or not data.windows then return false end
    for _, window in pairs(data.windows) do
        if window.instance and window.entityObj == object then
            return true
        end
    end
    return false
end

local function onLeftClick(object, x, y)
    local station = stationOf(object)
    if not station or not station.lmb then return end
    if getCore():isTutorial() then return end

    local speed = UIManager.getSpeedControls()
    if speed and speed:getCurrentGameSpeed() == 0 then return end

    local playerObj = getSpecificPlayer(0)
    if not playerObj or not playerObj:isAlive() or playerObj:isAiming() then return end

    local from, to = playerObj:getCurrentSquare(), object:getSquare()
    if not from or not to or from:isSomethingTo(to) then return end
    if playerObj:DistToSquared(object:getX() + 0.5, object:getY() + 0.5) >= 6 then return end

    local drag = getCell():getDrag(0)
    if drag and drag.Type == "ISDestroyCursor" then return end

    if isWindowOpenFor(object) then return end

    if ISEntityUI.CanOpenWindowFor(playerObj, object) then
        ISEntityUI.OpenWindow(playerObj, object)
    end
end
Events.OnObjectLeftMouseButtonUp.Add(onLeftClick)
