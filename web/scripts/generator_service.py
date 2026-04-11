import cadquery as cq
import json
import sys
import os

def export_obj(result, obj_path):
    """
    Manually exports a CadQuery result to a Wavefront OBJ file by tessellating it.
    """
    try:
        # Tesselate with 0.1 linear and 0.5 angular tolerance for a good balance
        vertices, triangles = result.val().tessellate(0.1, 0.5)
        
        with open(obj_path, 'w') as f:
            f.write("# OBJ exported from CadQuery Generator\n")
            for v in vertices:
                f.write(f"v {v.x} {v.y} {v.z}\n")
            for t in triangles:
                # OBJ indices are 1-based
                f.write(f"f {t[0]+1} {t[1]+1} {t[2]+1}\n")
        return obj_path
    except Exception as e:
        print(f"Warning: OBJ export failed: {e}", file=sys.stderr)
        return None

def create_from_spec(spec, output_path):
    """
    Highly robust STEP, STL, and OBJ generation from JSON.
    """
    def to_float(val, default=0.0):
        try:
            return float(val)
        except (ValueError, TypeError):
            return default

    # 1. Extraction with intelligent defaults
    L = to_float(spec.get("length"), 50.0)
    W = to_float(spec.get("width"), 30.0)
    H = to_float(spec.get("height"), 15.0)
    
    L, W, H = max(L, 1.0), max(W, 1.0), max(H, 1.0)
    flange_total_l = to_float(spec.get("total_length"), L)
    flange_t = to_float(spec.get("flange_thickness"), 3.0)
    
    if H <= flange_t:
        H = flange_t + 2.0 

    # 2. Base Construction (Flange)
    result = cq.Workplane("XY").rect(flange_total_l, W).extrude(flange_t)

    # 3. Add Holes
    holes = spec.get("holes", [])
    if isinstance(holes, list):
        for i, hole in enumerate(holes):
            try:
                center = hole.get("center", [0, 0])
                diameter = to_float(hole.get("diameter"), 5.0)
                cx = max(min(to_float(center[0]), flange_total_l/2 - 1), -flange_total_l/2 + 1)
                cy = max(min(to_float(center[1]), W/2 - 1), -W/2 + 1)
                result = (result.faces(">Z").workplane().center(cx, cy).circle(diameter/2).cutThruAll())
            except: pass

    # 4. Add Body
    try:
        body = (cq.Workplane("XY").workplane(offset=flange_t).rect(L, W).extrude(H - flange_t))
        result = result.union(body)
    except: pass

    # 5. Add Ribs
    if "ribs" in spec and isinstance(spec["ribs"], dict):
        try:
            rib_config = spec["ribs"]
            rib_w, rib_p, rib_d = to_float(rib_config.get("width"), 2.0), to_float(rib_config.get("pitch"), 10.0), to_float(rib_config.get("depth"), 2.0)
            if L > rib_p > 0:
                num_ribs = int(L / rib_p)
                for i in range(num_ribs + 1):
                    x_pos = -L/2 + i * rib_p
                    if abs(x_pos) > L/2: continue
                    rib = (cq.Workplane("XY").workplane(offset=H).center(x_pos, 0).rect(rib_w, W).extrude(rib_d))
                    result = result.union(rib)
        except: pass

    # 6. Add Wires
    wires = spec.get("wires", [])
    if isinstance(wires, list):
        for i, wire in enumerate(wires):
            try:
                path_pts = wire.get("path", [])
                if len(path_pts) >= 2:
                    pts = [cq.Vector(to_float(p[0]), to_float(p[1]), to_float(p[2] if len(p) > 2 else H/2)) for p in path_pts]
                    wire_path = cq.Workplane("XY").spline(pts)
                    wire_obj = (cq.Workplane("XY").workplane(offset=pts[0].z).center(pts[0].x, pts[0].y).circle(1.25).sweep(wire_path))
                    result = result.union(wire_obj)
            except: pass

    # 7. Exports
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # Export STEP (Industry standard CAD)
    cq.exporters.export(result, output_path)
    
    # Export STL (Preview)
    stl_path = output_path.replace('.step', '.stl')
    cq.exporters.export(result, stl_path)
    
    # Export OBJ (Requested for Mesh software)
    obj_path = output_path.replace('.step', '.obj')
    export_obj(result, obj_path)
    
    return [output_path, stl_path, obj_path]

if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(1)
    try:
        json_spec = sys.argv[1]
        output_file = sys.argv[2]
        data = json.load(open(json_spec, 'r')) if os.path.isfile(json_spec) else json.loads(json_spec)
        files = create_from_spec(data, output_file)
        print(f"Generated: {', '.join(files)}")
    except Exception as e:
        import traceback
        print(f"CRITICAL_ERROR: {str(e)}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        sys.exit(1)
