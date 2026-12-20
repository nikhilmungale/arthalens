import cairocffi as cairo, math, sys
def draw(path, S=1024, bg=True):
    surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,S,S); c=cairo.Context(surf); k=S/1024
    navy=(0x1B/255,0x2A/255,0x4A/255); cream=(0xF7/255,0xF3/255,0xE8/255); saffron=(0xF0/255,0x9A/255,0x2E/255)
    if bg:
        r=220*k; c.new_sub_path()
        for cx,cy,a in [(S-r,r,-90),(S-r,S-r,0),(r,S-r,90),(r,r,180)]:
            c.arc(cx,cy,r,math.radians(a),math.radians(a+90))
        c.close_path(); c.set_source_rgb(*navy); c.fill()
    cx,cy,R=448*k,448*k,250*k
    # handle
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(92*k); c.set_source_rgb(*saffron)
    a=math.radians(45); c.move_to(cx+(R+40*k)*math.cos(a),cy+(R+40*k)*math.sin(a)); c.line_to(cx+(R+215*k)*math.cos(a),cy+(R+215*k)*math.sin(a)); c.stroke()
    # lens ring
    c.set_source_rgb(*cream); c.set_line_width(64*k); c.arc(cx,cy,R,0,2*math.pi); c.stroke()
    # saffron crossbar first, then the rising chevron over it
    c.set_source_rgb(*saffron); c.set_line_width(44*k)
    c.move_to(cx-72*k,cy+40*k); c.line_to(cx+72*k,cy+40*k); c.stroke()
    c.set_source_rgb(*cream); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_width(58*k)
    c.move_to(cx-118*k,cy+112*k); c.line_to(cx,cy-120*k); c.line_to(cx+118*k,cy+112*k); c.stroke()
    surf.write_to_png(path)
draw("icon.png",1024)
