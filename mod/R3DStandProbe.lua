-- Local diagnostic. Observe the normal wheel-physics call without changing its arguments.
local probe = {now=0, nextSample=0, rigs={}, watched={}, signals=setmetatable({}, {__mode='k'})}
local marks = {0, 250, 500, 1000, 2000, 5000, 10000, 30000, 60000}
local prefix = '[R3D Standprobe] '

local function number(value)
    return type(value)=='number' and string.format('%.3f',value) or '-'
end

local function observeBrake(physics, brakeForce)
    if not probe.watched[physics.vehicle] or not physics.vehicle.isServer or not physics.vehicle.isAddedToPhysics then return end
    local sample = probe.signals[physics]
    if not sample then
        sample = {}
        probe.signals[physics] = sample
    end
    sample.time = probe.now
    sample.service = (brakeForce or 0) * physics.brakeFactor
    sample.hold = (brakeForce or 0) * physics.autoHoldBrakeFactor
end

local function ready(vehicle)
    return vehicle and vehicle.isServer and vehicle.isAddedToPhysics and vehicle.components
        and vehicle.components[1] and vehicle.components[1].node
end

local function model(vehicle)
    return (vehicle.configFileName or ''):match('([^/]+)%.xml$') or 'Zugmaschine'
end

local function pose(node)
    local x, _, z = localToWorld(node,0,0,0)
    local dx, _, dz = localDirectionToWorld(node,0,0,1)
    return {x=x, z=z, yaw=math.deg((math.atan2 or math.atan)(dx,dz))}
end

local function steeringAngle(vehicle, frameNode)
    -- Both DKs use component 2 for the steering carriage. Use the frame's
    -- axes so a slope or a common rotation does not change the reading.
    local axle = vehicle.components[2]
    if not axle or not axle.node or axle.node==0 or not localDirectionToLocal then return nil end
    local x, _, z = localDirectionToLocal(axle.node,frameNode,0,0,1)
    return math.deg((math.atan2 or math.atan)(x,z))
end

local function wheels(vehicle, now)
    local result = {ground=0, known=0, braked=0}
    for index,wheel in ipairs(vehicle.spec_wheels and vehicle.spec_wheels.wheels or {}) do
        local physics = wheel.physics
        if physics and physics.wheelShapeCreated and physics.hasGroundContact then
            result.ground = result.ground+1
            local signal = probe.signals[physics]
            local age = signal and now-signal.time
            if age and age<=250 then
                result.known = result.known+1
                if signal.hold>0 then result.braked = result.braked+1 end
            end
            local rpm = math.abs(getWheelShapeAxleSpeed(wheel.node,physics.wheelShape))*30/math.pi
            if result.rpm==nil or rpm>result.rpm then
                result.rpm, result.index, result.signal, result.age = rpm,index,signal,age
            end
        end
    end
    return result
end

local function measure(state, elapsed, periodic)
    for _,member in ipairs(state.members) do
        local point = pose(member.node)
        local dx, dz = point.x-member.start.x, point.z-member.start.z
        local distance = 100*math.sqrt(dx*dx+dz*dz)
        local yaw = (point.yaw-member.start.yaw+180)%360-180
        local wheel = wheels(member.vehicle,probe.now)
        local moved = member.moveAt==nil and (distance>=1 or math.abs(yaw)>=.15)
        local rolled = member.rollAt==nil and (wheel.rpm or 0)>=.5
        if moved then member.moveAt=elapsed end
        if rolled then member.rollAt=elapsed end
        if periodic or moved or rolled then
            local signal = wheel.signal
            local angle = member.vehicle~=state.root
                and ' Drehschemel_deg='..number(steeringAngle(member.vehicle,member.node)) or ''
            print(prefix..string.format('Zug=%d t=%.0fms %s#%d %s%s cm=%.2f yaw=%.2f rpm=%s Rad=%s Kontakt=%d Bremse(aktuell/AutoHold)=%s/%s Alter_ms=%s Haltebremse_Raeder=%d/%d',
                state.id, elapsed, member.name, member.node, moved and 'ERSTE_BEWEGUNG ' or '',
                rolled and 'ERSTE_RAD_DREHUNG' or '', distance, yaw, number(wheel.rpm), tostring(wheel.index or '-'),
                wheel.ground, number(signal and signal.service), number(signal and signal.hold),
                tostring(wheel.age or '-'), wheel.braked,wheel.known)..angle)
        end
    end
end

local function sameTrain(state, vehicles)
    if not state or #state.members~=#vehicles then return false end
    for index,vehicle in ipairs(vehicles) do
        if state.members[index].vehicle~=vehicle then return false end
    end
    return true
end

function probe:update(dt)
    self.now=self.now+dt
    if self.now<self.nextSample then return end
    self.nextSample=self.now+50
    local system = g_currentMission and g_currentMission.vehicleSystem
    if not system or not system.vehicles then return end
    local trains, watched, parked = {}, {}, {}
    for _,vehicle in ipairs(system.vehicles) do
        if ready(vehicle) and (model(vehicle)=='r3dDK15' or model(vehicle)=='r3dDK20') then
            local root = vehicle:getRootVehicle()
            if root~=vehicle and ready(root) and root.getIsMotorStarted then
                trains[root]=trains[root] or {root}
                table.insert(trains[root],vehicle)
                watched[root], watched[vehicle] = true, true
            end
        end
    end
    self.watched=watched
    for root,vehicles in pairs(trains) do
        if not root:getIsMotorStarted() then
            local state = self.rigs[root]
            if not sameTrain(state,vehicles) then
                state={id=root.components[1].node, root=root, start=self.now, mark=1, members={}}
                for _,v in ipairs(vehicles) do
                    local node = v.components[1].node
                    table.insert(state.members,{vehicle=v, node=node, name=model(v), start=pose(node)})
                end
                print(prefix..string.format('Zug=%d START Motor aus; Messraster 50 ms, Schwellen 1 cm / 0.15 Grad / 0.5 U/min',state.id))
            end
            parked[root]=state
            local mark = marks[state.mark]
            if mark then
                local elapsed = self.now-state.start
                local periodic = elapsed>=mark
                measure(state,elapsed,periodic)
                if periodic then
                    repeat state.mark=state.mark+1 until not marks[state.mark] or marks[state.mark]>elapsed
                end
            end
        end
    end
    self.rigs=parked
end

function probe:deleteMap()
    self.now, self.nextSample = 0, 0
    self.rigs, self.watched = {}, {}
    self.signals = setmetatable({}, {__mode='k'})
end

if WheelPhysics and WheelPhysics.updatePhysics and getWheelShapeAxleSpeed then
    WheelPhysics.updatePhysics = Utils.appendedFunction(WheelPhysics.updatePhysics, observeBrake)
    addModEventListener(probe)
else
    print(prefix..'Radphysik-Schnittstelle fehlt; Standprobe inaktiv')
end
