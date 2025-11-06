import os
from io import BytesIO
import requests
from typing import List, Dict, Tuple, Optional, Any
from PIL import Image, ImageFilter
from image_utils import resize_image, rotate_image, save_image


def load_image_src(src: Any) -> Image.Image:
    """Load a PIL image from a PIL.Image, local path, or URL. Returns RGBA image."""
    if isinstance(src, Image.Image):
        return src.convert("RGBA")
    if not isinstance(src, str):
        raise ValueError("src must be PIL.Image or str (path or URL)")
    if src.startswith(("http://", "https://")):
        resp = requests.get(src, timeout=15)
        resp.raise_for_status()
        return Image.open(BytesIO(resp.content)).convert("RGBA")
    if os.path.exists(src):
        return Image.open(src).convert("RGBA")
    raise FileNotFoundError(f"Cannot load image from {src}")


def apply_opacity(img: Image.Image, opacity: float) -> Image.Image:
    """Opacity between 0.0 - 1.0"""
    if opacity is None or opacity >= 1.0:
        return img
    if opacity <= 0.0:
        return Image.new("RGBA", img.size, (0,0,0,0))
    alpha = img.split()[-1].point(lambda p: int(p * opacity))
    out = img.copy()
    out.putalpha(alpha)
    return out


def build_shadow_for_element(img: Image.Image,
                          shadow_color: Tuple[int,int,int] = (0,0,0),
                          shadow_alpha: int = 150,
                          blur: int = 20,
                          spread: int = 0,
                          offset: Tuple[int,int] = (10,10)
                          ) -> Tuple[Image.Image, Tuple[int,int]]:
    """
    Build a colored shadow for the given rotated image (RGBA).
    Returns (shadow_image, offset).
    Shadow image is same size as img (before offset).
    """
    
    # extract alpha channel
    alpha = img.split()[-1]
    
    if spread and spread > 0:
        alpha = alpha.filter(ImageFilter.GaussianBlur(spread))
        
    # colored base with requested alpha
    colored = Image.new("RGBA", img.size, (*shadow_color, shadow_alpha))
    shadow = Image.new("RGBA", img.size, (0,0,0,0))
    shadow.paste(colored, (0,0), alpha)
    
    if blur and blur > 0:
        shadow = shadow.filter(ImageFilter.GaussianBlur(blur))
        
    return shadow, offset



def scale_to_fit(rot_w: int, rot_h: int, max_w: int, max_h: int) -> float:
    """Return scale factor <=1 to fit rotated bbox into (max_w,max_h)."""
    if rot_w <= max_w and rot_h <= max_h:
        return 1.0
    sx = max_w / rot_w
    sy = max_h / rot_h
    return min(sx, sy)



def integrate_elements(elements: List[Dict],
                          output_path: str = f"output{os.sep}.png",
                          base_image: Optional[Any] = None,
                          flatten_to_rgb: bool = False,
                          rgb_bg: Tuple[int,int,int] = (255,255,255)
                          ) -> Image.Image:
    """
    elements: list of dicts. Each dict supports keys:
      - src: PIL.Image or local path or URL (required)
      - x, y: center placement coords (ints)
      - z_index: int (default 0)
      - w, h: optional desired size BEFORE rotation (ints)
      - rotation: degrees (float, default 0)
      - opacity: 0.0-1.0 (float, default 1.0)
      - shadow_color: (r,g,b) default (0,0,0)
      - shadow_alpha: 0-255 default 150
      - shadow_blur: int default 20
      - shadow_spread: int default 0
      - shadow_offset: (ox,oy) default (10,10)
    base_image: optional PIL/path/URL. If None, the element with lowest z_index is used as base.
    """

    items = []
    
    for item in elements:
        if "src" not in item:
            raise ValueError("Each element dict must include 'src'")
        
        img = load_image_src(item["src"])
    
        items.append({**item, "image": img})

    # Choose Base
    if base_image is not None:
        base = load_image_src(base_image)
    else:
        items_sorted = sorted(items, key=lambda x: x.get("z_index", 0))
        base = items_sorted[0]["image"]

    base = base.convert("RGBA")
    canvas_w, canvas_h = base.size
    final = base.copy()

    # Sort by z-index
    items = sorted(items, key=lambda x: x.get("z_index", 0))

    # If base was taken from elements, skip drawing that element again
    if base_image is None:
        items = items[1:]

    for idx, it in enumerate(items):

        img: Image.Image = it["src"].convert("RGBA")

        # optional requested size BEFORE rotation
        req_w = it.get("w")
        req_h = it.get("h")
        if req_w and req_h:
            img = resize_image(img, (int(req_w), int(req_h)))

        # apply opacity (0.0 - 1.0)
        opacity = float(it.get("opacity", 1.0))
        img = apply_opacity(img, opacity)

        # rotate (expand True so bounding box grows)
        rotation = float(it.get("rotation", 0.0) or 0.0)
        if rotation != 0.0:
            img = rotate_image(img, rotation)
        
        w, h = img.size

        # interpret x,y as TOP LEFT
        top_left_x = int(it.get("x", 0))
        top_left_y = int(it.get("y", 0))
        
        # Ensure element fits the base canvas (auto-scale if too big)
        max_w = canvas_w - top_left_x
        max_h = canvas_h - top_left_y

        scale = scale_to_fit(w, h, max_w, max_h)
        if scale < 1.0:
            new_w = max(1, int(w * scale))
            new_h = max(1, int(h * scale))
            img = resize_image(img, (new_w, new_h)) 
            w, h = new_w, new_h


        # Build shadow from rotated image if requested
        shadow_config_present = any(k in it for k in ("shadow_color","shadow_alpha","shadow_blur","shadow_spread","shadow_offset"))
        if it.get("shadow", False) or shadow_config_present:
            shadow_color = tuple(it.get("shadow_color", (0,0,0)))
            shadow_alpha = int(it.get("shadow_alpha", it.get("shadow_opacity", 150)))
            shadow_blur = int(it.get("shadow_blur", 20))
            shadow_spread = int(it.get("shadow_spread_radius", it.get("shadow_spread", 0)))
            shadow_offset = tuple(it.get("shadow_offset", (10,10)))
            shadow_img, offset = build_shadow_for_element(img, shadow_color, shadow_alpha, shadow_blur, shadow_spread, shadow_offset)
        else:
            shadow_img, offset = None, (0,0)

        
        # Paste shadow 
        if shadow_img is not None:
            # shadow_img should be pasted at (top_left + offset)
            sx = top_left_x + offset[0]
            sy = top_left_y + offset[1]
            
            # create layer sized like canvas to paste
            layer_shadow = Image.new("RGBA", final.size, (0,0,0,0))
            layer_shadow.paste(shadow_img, (sx, sy), shadow_img)
            final = Image.alpha_composite(final, layer_shadow)

        # Paste rotated image
        layer_el = Image.new("RGBA", final.size, (0,0,0,0))
        layer_el.paste(final, (top_left_x, top_left_y), final)
        final = Image.alpha_composite(final, layer_el)

    # save output
    if flatten_to_rgb:
        out = Image.new("RGB", final.size, rgb_bg)
        out.paste(final, mask=final.split()[-1])
        save_image(out, output_path)
        
    else:
        save_image(final, output_path)

    return final
