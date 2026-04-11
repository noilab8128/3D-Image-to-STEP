import cadquery as cq

# Dimensions in mm
BODY_L = 106.0
BODY_W = 88.0
BODY_H = 48.0
TOTAL_L = 131.0
FLANGE_T = 3.0
RIB_D = 2.0
RIB_W = 2.0
RIB_P = 5.0

# 1. Create the base flange/plate
# Center at (0,0,0)
base = cq.Workplane("XY").rect(TOTAL_L, BODY_W).extrude(FLANGE_T)

# 2. Add mounting slots
# Estimate positions: 12.5mm extension on each side. Center of slot roughly at margin.
slot_l = 10.0
slot_w = 6.0
slot_offset_x = TOTAL_L/2 - 6.25
slot_offset_y = BODY_W/4

base = (base.faces(">Z").workplane()
        .pushPoints([
            (slot_offset_x, slot_offset_y), 
            (slot_offset_x, -slot_offset_y),
            (-slot_offset_x, slot_offset_y), 
            (-slot_offset_x, -slot_offset_y)
        ])
        .slot2D(slot_l, slot_w)
        .cutThruAll())

# 3. Create the main body
# The body sits on top of the flange.
body = (cq.Workplane("XY")
        .workplane(offset=FLANGE_T)
        .rect(BODY_L, BODY_W)
        .extrude(BODY_H - FLANGE_T))

# 4. Add cooling fins/ribs
# We'll add ribs to the side faces and top?
# The image shows ribs on the top surface.
num_ribs = int(BODY_L / RIB_P) - 1
for i in range(num_ribs):
    x_pos = -BODY_L/2 + (i + 1) * RIB_P
    rib = (cq.Workplane("XY")
           .workplane(offset=BODY_H)
           .center(x_pos, 0)
           .rect(RIB_W, BODY_W)
           .extrude(RIB_D))
    body = body.union(rib)

# 5. Model Wires (simplified as cylinders/splines)
# Long wires (Red/Black) - 240mm
# Wires with connector - 165mm
wire_dia = 2.5
wire_exit_x = BODY_L / 2
wire_exit_z = BODY_H / 2

# Wire 1 (Yellow) - 240mm
path1 = cq.Workplane("XZ").workplane(offset=BODY_W/4).spline([
    (wire_exit_x, wire_exit_z),
    (wire_exit_x + 50, wire_exit_z + 20),
    (wire_exit_x + 150, wire_exit_z + 40),
    (wire_exit_x + 240, wire_exit_z + 50)
])
wire1 = cq.Workplane("YZ").workplane(offset=wire_exit_x).circle(wire_dia/2).sweep(path1)

# Wire 2 (Red/Black pair - simplified as one for now or two close ones)
path2 = cq.Workplane("XZ").workplane(offset=-BODY_W/4).spline([
    (wire_exit_x, wire_exit_z),
    (wire_exit_x + 40, wire_exit_z - 10),
    (wire_exit_x + 100, wire_exit_z),
    (wire_exit_x + 165, wire_exit_z + 10)
])
wire2 = cq.Workplane("YZ").workplane(offset=wire_exit_x).circle(wire_dia/2).sweep(path2)

# 6. Add White Connectors
conn_w = 20.0
conn_h = 15.0
conn_d = 12.0
connector = (cq.Workplane("XY")
             .workplane(offset=wire_exit_z + 50) # Approx position at end of wire 2
             .center(wire_exit_x + 165 + conn_d/2, -BODY_W/4)
             .rect(conn_d, conn_w)
             .extrude(conn_h))

# Fuse everything together
result = base.union(body).union(wire1).union(wire2).union(connector)

# Export
cq.exporters.export(result, "dc_dc_converter.step")
print("Exported dc_dc_converter.step successfully.")
