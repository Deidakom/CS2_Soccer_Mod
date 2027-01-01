"""Pitch access. The same neutral kit of parts for both sides, only the lettering changes."""
from lib import box, collision, reset, text, export, math


def portal(label):
    reset()
    # Local -Y faces the pitch. The head wall is 146 units behind the origin.
    # Return the cladding to the wall, keeping the two original 280-unit feet.
    def bar(material, a, b, y, depth, width):
        x1, z1 = a
        x2, z2 = b
        angle = math.degrees(math.atan2(x2 - x1, z2 - z1))
        box(material, (width, depth, math.hypot(x2-x1, z2-z1) + .42),
            ((x1+x2)/2, y, (z1+z2)/2), rot=(0,angle,0), bevel=.12, segments=1)

    def arch(material, offset, y, depth, width):
        path = [(-95+offset, 5), (-95+offset, 91-offset*.4), (-69+offset*.4, 117-offset),
                (69-offset*.4, 117-offset), (95-offset,91-offset*.4), (95-offset,5)]
        for a,b in zip(path,path[1:]):
            bar(material,a,b,y,depth,width)

    # Recessed charcoal panels with exposed aluminium battens.
    arch("tunnel_wall",0,3.2,286.4,3.5)
    for i in range(8):
        y = -138 + i*40
        arch("steel_dark",0,y,3.5,6.5)
        arch("steel_brushed",-3.4,y,1.6,.65)
    for s in (-1,1):
        collision((10,280,10),(s*95,0,5))
        box("rubber_black",(10,286,10),(s*95,3,5),bevel=.6,segments=1)
        box("steel_dark",(2,284,18),(s*98,3,16),segments=1)
        box("steel_brushed",(1,284,2),(s*99,3,26),segments=1)
        # Flush guide lights at ankle level and above the walking line.
        box("ceiling_light",(.6,279,1.6),(s*91,3,14))
        box("steel_dark",(3,281,6),(s*92.5,3,14),segments=1)
        box("ceiling_light",(3,276,1),(s*50,3,113.1),segments=1)
        for j in range(3):
            y = -99 + j*80
            box("steel_dark",(1,24,3),(s*97, y,82),segments=1)
            box("steel_brushed",(1,15,1),(s*97.6,y,82),segments=1)

    # Broad chamfered bezel. Header bottom at 98, clear of the player.
    arch("steel_brushed",1,-139,7,10)
    arch("steel_dark",5,-142,4,5)
    arch("ceiling_light",5,-144.2,.65,1.5)
    box("sign_back",(136,7,16),(0,-139,106),bevel=.45,segments=1)
    letters = text("paint_white",label,13,(0,-143,105.6),depth=.65)
    letters.data.bevel_depth=0
    letters.data.resolution_u=3
    for s in (-1,1):
        box("steel_brushed",(35,.4,1),(s*44,-142.8,106))
        box("ceiling_light",(8,.5,1.4),(s*59,-143,106))
    export()
