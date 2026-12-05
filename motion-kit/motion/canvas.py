"""Default format for pre-canvas configs."""
def format_of(config, scale=1):
    canvas = config.get("canvas", {})
    w, h = canvas.get("width",1080), canvas.get("height",1920)
    fps = canvas.get("fps",30)
    if any(type(v) is not int or v <= 0 for v in (w,h,fps)) or w%2 or h%2:
        raise ValueError("Use positive integer FPS and even canvas dimensions")
    # yuv420p preview also needs even dimensions.
    return (max(2,2*round(w*scale/2)),max(2,2*round(h*scale/2))),fps
