-- Exercise the copy of the diagnostic shipped in the test ZIP.
local listener, lines, poses, calls = nil, {}, {}, 0
local steering = {[12]={frame=2, angle=0}, [13]={frame=3, angle=-27}}
local output = print
function print(line) lines[#lines+1]=line end
function addModEventListener(probe) listener=probe end
function localToWorld(node) return poses[node],0,0 end
function localDirectionToWorld() return 0,0,1 end
function localDirectionToLocal(node, frame, x, y, z)
    local axle = steering[node]
    assert(axle.frame==frame and x==0 and y==0 and z==1)
    local angle = math.rad(axle.angle)
    return math.sin(angle),0,math.cos(angle)
end
function getWheelShapeAxleSpeed(node) return node.speed end

Utils={appendedFunction=function(original,after)
    return function(...)
        original(...)
        after(...)
    end
end}
WheelPhysics={updatePhysics=function(_,brake,torque)
    assert(type(brake)=='number' and torque==0)
    calls=calls+1
end}

local function vehicle(id,name)
    poses[id]=id*10
    local v={isServer=true, isAddedToPhysics=true, components={{node=id}}, configFileName='mod/'..name..'.xml'}
    local physics={vehicle=v, wheelShapeCreated=true, wheelShape=0, hasGroundContact=true, brakeFactor=1, autoHoldBrakeFactor=1.5}
    v.wheel={node={speed=0},physics=physics}
    v.spec_wheels={wheels={v.wheel}}
    return v
end

local root, a, b = vehicle(1,'r3dTrac'), vehicle(2,'r3dDK15'), vehicle(3,'r3dDK20')
a.components[2]={node=12}
b.components[2]={node=13}
root.motor=true
function root:getIsMotorStarted() return self.motor end
function a:getRootVehicle() return root end
function b:getRootVehicle() return root end
g_currentMission={vehicleSystem={vehicles={root,a,b}}}
dofile(arg[1])
assert(listener)
listener:update(50)
assert(#lines==0)

for _,v in ipairs({root,a,b}) do WheelPhysics.updatePhysics(v.wheel.physics, v==b and 0 or 2,0) end
root.motor=false
listener:update(50)
assert(#lines==4 and lines[1]:find('START',1,true))
assert(lines[3]:find('r3dDK15#2',1,true) and lines[3]:find('2.000/3.000',1,true))
assert(lines[4]:find('r3dDK20#3',1,true) and lines[4]:find('0.000/0.000',1,true))
assert(not lines[2]:find('Drehschemel_deg=',1,true))
assert(lines[3]:find('Drehschemel_deg=0.000',1,true))
assert(lines[4]:find('Drehschemel_deg=-27.000',1,true))

b.wheel.node.speed=.1
listener:update(50.5)
assert(lines[#lines]:find('r3dDK20#3 ERSTE_RAD_DREHUNG',1,true))
assert(not lines[#lines]:find('ERSTE_BEWEGUNG',1,true))
poses[2]=poses[2]+.025
steering[12].angle=12.5
listener:update(50)
assert(lines[#lines]:find('r3dDK15#2 ERSTE_BEWEGUNG',1,true))
assert(lines[#lines]:find('Drehschemel_deg=12.500',1,true))
poses[3]=poses[3]+.025
listener:update(50)
assert(lines[#lines]:find('r3dDK20#3 ERSTE_BEWEGUNG',1,true))
listener:update(200)
assert(lines[#lines]:find('Haltebremse_Raeder=0/0',1,true))
steering[13].angle=-41
listener:update(60000)
assert(lines[#lines]:find('Drehschemel_deg=-41.000',1,true))
assert(calls==3)

root.motor=true
listener:update(50)
root.motor=false
b.components[2]=nil
listener:update(50)
assert(lines[#lines-3]:find('START',1,true))
assert(lines[#lines]:find('Drehschemel_deg=-',1,true))
listener:deleteMap()
g_currentMission=nil
listener:update(50)
output('Standprobe: Motorstopp, Drehschemelwinkel, erste Radrotation und Bewegung, Bremssignal und Neustart geprüft')
