"""Authored automatic pin coupling, in local road coordinates."""
from profiles import rounded, solid

PIN = "Zugmaul"


def build_pin(g):
    paint = 'frame'
    g.part(PIN)
    g.box(paint,(0,0,.196),(.313,.124,.044),.006)
    for s in (-1,1):
        for y in (-.033,.033):
            x=s*.127
            g.rod('steel',(x,y,.176),(x,y,.161),.013,6)
    g.rod('steel',(0,0,.177),(0,0,.113),.059,20)
    g.box(paint,(0,0,.100),(.121,.148,.057),.011)
    # Open, flared jaws with a steel through-pin and a release handle.
    for sign in (-1,1):
        rings=[]
        for z,w,gap,thickness in ((-.086,.119,.074,.017),(-.082,.124,.068,.026),
                                  (-.076,.125,.064,.029),(-.012,.084,.039,.029),
                                  (.002,.079,.038,.029),(.086,.067,.038,.029)):
            rings.append([(x,y,z) for x,y in rounded(0,sign*(gap+thickness/2),2*w,thickness,.009,3)])
        solid(g,paint,rings)
    g.rod('silver',(0,-.079,0),(0,.073,0),.019,16)
    g.rod('steel',(0,-.077,0),(0,-.062,0),.031,16)
    g.box(paint,(0,.100,.024),(.084,.075,.106),.013)
    g.rod('steel',(0,.136,.021),(0,.150,.021),.026,12)
    g.rod('steel',(0,.145,.024),(-.080,.180,.042),.007,10)
    g.rod('rubber',(-.076,.178,.041),(-.145,.180,.042),.012,12)
    g.rod('red',(.030,.106,0),(.049,.106,0),.009,10)
