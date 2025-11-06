from rembg import remove, new_session
from PIL import Image, ImageDraw, ImageOps, ImageEnhance
import os
import requests
import io
import numpy as np
from typing import Optional



# Generate random pathname

def generate_random_pathname(extension: str = ".png") -> str:
    import uuid
    random_name = str(uuid.uuid4())
    return f"frame_output_{random_name}{extension}"


# LOAD IMAGE

def load_image(source: str):
    
    if not source or not isinstance(source, (str, os.PathLike)):
        raise TypeError(f"Invalid image source: {source}")

    try:
        # URL case
        if str(source).startswith(("http://", "https://")):
            print(f"Fetching image from URL: {source}")
            response = requests.get(source, timeout=10)  # add timeout
            response.raise_for_status()  # raise HTTPError for 4xx/5xx
            img_bytes = io.BytesIO(response.content)
            img = Image.open(img_bytes).convert("RGBA")
            print("Image loaded successfully from URL")
            return img

        # local path case
        else:
            if not os.path.isfile(source):
                raise FileNotFoundError(f"No file found at {source}")

            print(f"Loading image from local path: {source}")
            return Image.open(source).convert("RGBA")

    except requests.exceptions.MissingSchema:
        raise ValueError(f"Invalid URL format: {source}")

    except requests.exceptions.ConnectionError:
        raise RuntimeError(f"Network error: Could not connect to {source}")

    except requests.exceptions.Timeout:
        raise RuntimeError(f"Request timed out while fetching image from {source}")

    except requests.exceptions.HTTPError as e:
        raise RuntimeError(f"HTTP error while fetching image: {e}")

    except Exception as e:
        raise RuntimeError(f"Error loading image: {e}")



# SAVE IMAGE

def save_image(img, path: Optional[str] = None):
    
    if path and not isinstance(path, (str, os.PathLike)):
        raise TypeError(f"Invalid image path: {path}")
    
    if path is None:
        path = generate_random_pathname(".png")
        
    
    try:
        img.save(path)
        
    except Exception as e:
        raise RuntimeError(f"Error saving image: {e}")





# REMOVE BACKGROUND

def remove_background(img):
    
    if not isinstance(img, Image.Image):
        raise TypeError("Expected PIL.Image.Image object for background removal.")

    try:
        print("Removing background")
        session = new_session("isnet-general-use")
        
        return remove(img, session=session)
    
    except Exception as e:
        print(f"Error removing background: {e}")
        raise RuntimeError(f"Error removing background: {e}")




# RESIZE IMAGE

def resize_image(img, dimensions: tuple[int, int]):
    # Handle "None" case 
    if dimensions is None:
        return img

    # Validate type (must be a tuple or list)
    if not isinstance(dimensions, (tuple, list)):
        raise TypeError(f"Dimensions must be a tuple or list, got {type(dimensions)}")

    # Validate length (must be 2)
    if len(dimensions) != 2:
        raise ValueError(f"Dimensions must have 2 values (width, height), got {len(dimensions)}")

    width, height = dimensions

    # Validate element types (must be int)
    if not (isinstance(width, int) and isinstance(height, int)):
        raise TypeError(f"Dimensions (width, height) must be integers, got ({type(width)}, {type(height)})")
        
    # Validate element values (must be > 0)
    if width <= 0 or height <= 0:
        raise ValueError(f"Dimensions (width, height) must be positive, got {dimensions}")
    
    try:
        print(f"Resizing image to dimensions {dimensions}")
        return img.resize(dimensions, Image.Resampling.LANCZOS)
    
    except Exception as e:
        print(f"Error resizing image: {e}")
        raise RuntimeError(f"Error resizing image: {e}")




# ROTATE IMAGE

def rotate_image(img, angle: int | float):
    if angle is None:
        return img

    if not isinstance(angle, (int, float)):
        raise TypeError(f"Enhancement angle must be a number, but got {type(angle)}")

    if isinstance(angle, (int, float)):
        angle = angle % 360

    if angle == 0:
        return img 
    
    try:
        print(f"Rotating image by {angle} degrees")
        return img.rotate(angle, expand=True, fillcolor=(255, 255, 255, 0))
    
    except Exception as e:
        print(f"Error rotating image: {e}")
        raise RuntimeError(f"Error rotating image: {e}")




# ADJUST BRIGHTNESS

def adjust_brightness(img, factor: float):
    
    if factor is None:
        return img

    if not isinstance(factor, (int, float)):
        raise TypeError(f"Enhancement factor must be a number, but got {type(factor)}")

    if factor == 1.0:
        return img 
    
    try:
        print(f"Adjusting brightness by factor {factor}")
        return ImageEnhance.Brightness(img).enhance(factor)
    
    except Exception as e:
        print(f"Error adjusting brightness: {e}")
        raise RuntimeError(f"Error adjusting brightness: {e}")




# ADJUST CONTRAST    
    
def adjust_contrast(img, factor):

    if factor is None:
        return img

    if not isinstance(factor, (int, float)):
        raise TypeError(f"Enhancement factor must be a number, but got {type(factor)}")

    if factor == 1.0:
        return img 
    
    try:
        print(f"Adjusting contrast by factor {factor}")
        adjusted_img = ImageEnhance.Contrast(img).enhance(factor)
        return adjusted_img
    
    except Exception as e:
        print(f"Error adjusting contrast: {e}")
        raise RuntimeError(f"Error adjusting contrast: {e}")




# ADJUST SHARPNESS

def adjust_sharpness(img, factor):

    if factor is None:
        return img

    if not isinstance(factor, (int, float)):
        raise TypeError(f"Enhancement factor must be a number, but got {type(factor)}")
    
    if factor == 1.0:
        return img 
    
    try:
        print(f"Adjusting sharpness by factor {factor}")
        adjusted_img = ImageEnhance.Sharpness(img).enhance(factor)
        return adjusted_img
    
    except Exception as e:
        print(f"Error adjusting sharpness: {e}")
        raise RuntimeError(f"Error adjusting sharpness: {e}")
  
  
    

# CHANGE HUE 

def adjust_hue(img, factor: float):
    if factor is None:
        return img

    if not isinstance(factor, (int, float)):
        raise TypeError(f"Hue factor must be a number, but got {type(factor)}")
    
    if factor == 0.0:
        return img 
    
    try:
        # Convert to HSV color space
        hue_img_hsv = img.convert("HSV")
        
        # Convert PIL image to a NumPy array, using a larger data type (int32)
        # to prevent intermediate overflow during the addition/modulo operations
        np_img = np.array(hue_img_hsv, dtype=np.int32)
        
        # The 'H' channel is index 0. Calculate the shift amount (0 to 255)
        # We perform calculations using standard Python ints/floats
        shift_amount_internal = int(factor * 255)

        print(f"Adjusting hue by factor {factor} ({shift_amount_internal} internal units)")
        
        # Apply the circular shift using modulo arithmetic
        # The result of the modulo is within 0-255 range, which fits into uint8
        np_img[:, :, 0] = (np_img[:, :, 0] + shift_amount_internal) % 256
        
        # Convert the array back to uint8 dtype
        np_img = np_img.astype(np.uint8)

        # Convert the modified NumPy array back to a PIL Image object (still in HSV mode)
        img_hsv_modified = Image.fromarray(np_img, "HSV")
        
        # Convert back to RGBA for consistency
        return img_hsv_modified.convert("RGBA")
    
    except Exception as e:
        print(f"Error adjusting hue: {e}")
        raise RuntimeError(f"Error adjusting hue: {e}")





# CROP IMAGE WITH SHAPE

def crop_image(img, crop_shape, crop_dimensions, corner_radius):
    
    if crop_shape is None and crop_dimensions is None:
        return img
    
    try:
        img_width, img_height = img.size
        box = None
        
        if crop_shape not in {"rectangle", "circle", "rounded_rectangle"}:
            raise ValueError(f"Invalid crop_shape '{crop_shape}'.")

        
        # Validate crop_dimensions
        
        if crop_dimensions:
            print(f"Validating crop_dimensions: {crop_dimensions}")

            # Check type and length
            if not isinstance(crop_dimensions, (list, tuple)):
                raise TypeError(f"crop_dimensions must be a list or tuple, got {type(crop_dimensions)}")
            
            if len(crop_dimensions) != 4:
                raise ValueError(f"crop_dimensions must have 4 values (left, top, right, bottom), got {len(crop_dimensions)}")

            left, top, right, bottom = crop_dimensions

            # Check element type
            if not all(isinstance(val, int) for val in [left, top, right, bottom]):
                 raise TypeError("All crop_dimensions values must be integers.")

            # Check for negative coordinates
            if left < 0 or top < 0:
                raise ValueError(f"Crop coordinates cannot be negative. Got: {(left, top, right, bottom)}")

            # Check if box is outside the image bounds
            if right > img_width or bottom > img_height:
                raise ValueError(
                    f"Crop dimensions ({right}, {bottom}) are outside the "
                    f"image bounds ({img_width}, {img_height})"
                )

            # Check for zero/negative width (left >= right)
            if left >= right:
                raise ValueError(f"Crop 'left' coordinate ({left}) must be less than 'right' coordinate ({right})")

            # Check for zero/negative height (top >= bottom)
            if top >= bottom:
                raise ValueError(f"Crop 'top' coordinate ({top}) must be less than 'bottom' coordinate ({bottom})")

       
            box = (left, top, right, bottom)
        
        else:
            # No dimensions provided, default to full image for shape masking.
            print("No crop_dimensions provided, using full image size for shape mask.")
            box = (0, 0, img_width, img_height)

        print(f"Cropping image with shape {crop_shape} and dimensions {crop_dimensions}")
        
        cropped = img.crop(box)
        
        if crop_shape == "rounded_rectangle" and corner_radius:
            max_allowed_radius = min(cropped.size) // 2
            
            if corner_radius > max_allowed_radius:
                raise ValueError(
                f"corner_radius ({corner_radius}) is too large for crop size {cropped.size}. "
                f"Max allowed is {max_allowed_radius}."
            )
        
        # Create mask for shape
        mask = Image.new("L", cropped.size, 0)
        draw = ImageDraw.Draw(mask)

        if crop_shape == "circle":
            print("Applying circular crop")
            draw.ellipse([0, 0, cropped.width, cropped.height], fill=255)
            
        elif crop_shape == "rounded_rectangle":
            print("Applying rounded rectangle crop")
            draw.rounded_rectangle([0, 0, cropped.width, cropped.height], radius=corner_radius or 0, fill=255)
            
        else:
            print("Applying rectangular crop")
            draw.rectangle([0, 0, cropped.width, cropped.height], fill=255)

        shaped = Image.new("RGBA", cropped.size, (255, 255, 255, 0))
        shaped.paste(cropped, (0, 0), mask=mask)
        
        print("Cropping completed successfully")
        return shaped

    except Exception as e:
        print(f"Error cropping image: {e}")
        raise RuntimeError(f"Error cropping image: {e}")

  
  
  


# HELPER FOR CUSTOM BORDER TYPES 

import math

def draw_dashed_shape(draw, shape_coords, color, width, dash_length, shape_type, corner_radius=0):
    """Draw dashed outlines for rectangle, circle, ellipse, and rounded rectangle."""

    x1, y1 = shape_coords[0]
    x2, y2 = shape_coords[1]

    # ---------- RECTANGLE ----------
    if shape_type == "rectangle":
        for i in range(x1, x2, 2 * dash_length):
            draw.line([(i, y1), (min(i + dash_length, x2), y1)], fill=color, width=width)
            draw.line([(i, y2), (min(i + dash_length, x2), y2)], fill=color, width=width)

        for i in range(y1, y2, 2 * dash_length):
            draw.line([(x2, i), (x2, min(i + dash_length, y2))], fill=color, width=width)
            draw.line([(x1, i), (x1, min(i + dash_length, y2))], fill=color, width=width)
        return

    # ---------- CIRCLE / ELLIPSE ----------
    elif shape_type in ("circle", "ellipse"):
        # Approx ellipse perimeter
        rx = (x2 - x1) / 2
        ry = (y2 - y1) / 2
        perimeter = math.pi * (3*(rx+ry) - math.sqrt((3*rx+ry)*(rx+3*ry)))

        dash_angle = (dash_length / perimeter) * 360
        gap_angle = dash_angle

        angle = 0
        while angle < 360:
            draw.arc(shape_coords, start=angle, end=angle + dash_angle, fill=color, width=width)
            angle += dash_angle + gap_angle
        return

    # ---------- ROUNDED RECTANGLE ----------
    elif shape_type == "rounded_rectangle":
        if corner_radius <= 0:
            corner_radius = min((x2 - x1), (y2 - y1)) // 10  # fallback radius

        # Straight edges
        for i in range(x1 + corner_radius, x2 - corner_radius, 2 * dash_length):
            draw.line([(i, y1), (min(i + dash_length, x2 - corner_radius), y1)], fill=color, width=width)
            draw.line([(i, y2), (min(i + dash_length, x2 - corner_radius), y2)], fill=color, width=width)

        for i in range(y1 + corner_radius, y2 - corner_radius, 2 * dash_length):
            draw.line([(x2, i), (x2, min(i + dash_length, y2 - corner_radius))], fill=color, width=width)
            draw.line([(x1, i), (x1, min(i + dash_length, y2 - corner_radius))], fill=color, width=width)

        # Rounded corners (4 quarter arcs)
        # TL, TR, BR, BL
        draw.arc([x1, y1, x1 + 2*corner_radius, y1 + 2*corner_radius], 180, 270, fill=color, width=width)
        draw.arc([x2 - 2*corner_radius, y1, x2, y1 + 2*corner_radius], 270, 360, fill=color, width=width)
        draw.arc([x2 - 2*corner_radius, y2 - 2*corner_radius, x2, y2], 0, 90, fill=color, width=width)
        draw.arc([x1, y2 - 2*corner_radius, x1 + 2*corner_radius, y2], 90, 180, fill=color, width=width)
        return

    else:
        print(f" Unsupported dashed shape: {shape_type}, drawing solid instead.")
        draw.rectangle(shape_coords, outline=color, width=width)
     


def add_border(img, border_type, border_width, border_color, corner_radius, dash_length):
    if not border_width or border_width <= 0:
        print("No border width specified, skipping border addition.")
        return img
    
    try:
        draw = ImageDraw.Draw(img)
        
        # Coordinates for the outer edge of the border.
        # Pillow's draw methods for `width > 1` draw inward from these bounds.
        x1, y1 = 0, 0
        x2, y2 = img.width - 1, img.height - 1
        shape_coords = [(x1, y1), (x2, y2)]

        if border_type == "circle":
            # For a true circle, the canvas should ideally be square
            if img.width != img.height:
                print("Warning: Circular border works best on a square canvas.")
            draw.ellipse(shape_coords, outline=border_color, width=border_width)
            
        if border_type == "ellipse":
            if img.width == img.height:
                print("Warning: Elliptical border on a square canvas is effectively circular.")
            draw.ellipse(shape_coords, outline=border_color, width=border_width)
            
        elif border_type == "rounded_rectangle":
            # Ensure radius fits within the smallest dimension
            max_radius = min(img.width // 2, img.height // 2)
            radius_val = int(min(corner_radius or 0, max_radius))
            draw.rounded_rectangle(shape_coords, radius=radius_val, outline=border_color, width=border_width)
            
        elif border_type == "dashed_rectangle":
            draw_dashed_shape(draw, shape_coords, border_color, border_width, dash_length, "rectangle")

        elif border_type == "dashed_circle":
            draw_dashed_shape(draw, shape_coords, border_color, border_width, dash_length, "circle")

        elif border_type == "dashed_ellipse":
            draw_dashed_shape(draw, shape_coords, border_color, border_width, dash_length, "ellipse")

        elif border_type == "dashed_rounded_rectangle":
            draw_dashed_shape(draw, shape_coords, border_color, border_width, dash_length, "rounded_rectangle", corner_radius)

        elif border_type == "rectangle": # Default to rectangle
            draw.rectangle(shape_coords, outline=border_color, width=border_width)

        return img
    
    except Exception as e:
        print(f"Error adding border: {e}")
        raise RuntimeError(f"Error adding border: {e}")



# CREATE CANVAS WITH CUSTOM BORDER TYPE

def create_canvas_with_custom_border(canvas_size: tuple[int, int], border_width: int, border_color: tuple[int], border_type: str, corner_radius: float, dash_length: int, output_path: str, transparency: float):
    try:
        print(f"Creating canvas of size {canvas_size} with border width {border_width}, color {border_color}, shape/type {border_type}, and corner radius {corner_radius}")
        canvas = Image.new("RGBA", canvas_size, (255, 255, 255, 0))
        
        if len(border_color) == 3:
            alpha = int(transparency * 255)
            border_color = (*border_color, alpha)
        
        canvas_with_border = add_border(canvas, border_type, border_width, border_color, corner_radius, dash_length)
        
        print(f"Saving canvas with custom border to {output_path}")
        save_image(canvas_with_border, output_path)
        
    except Exception as e:
        print(f"Error creating canvas with custom border: {e}")
        raise RuntimeError(f"Error creating canvas with custom border: {e}")




# CREATE SOLID COLOR BACKGROUND CANVAS

def create_background_canvas(canvas_size: tuple[int, int], background_color: tuple[int], output_path: str, transparency: float = 1.0): 
    try:
        print(f"Creating background canvas of size {canvas_size} with color {background_color}")

        if len(background_color) == 3:
            alpha = int(transparency * 255)
            background_color = (*background_color, alpha)

        canvas = Image.new("RGBA", canvas_size, background_color)
        canvas.save(output_path)

    except Exception as e:
        print(f"Error creating background canvas: {e}")
        raise RuntimeError(f"Error creating background canvas: {e}")



# CREATE SHAPE CANVAS

def create_shape_canvas(canvas_size: tuple[int, int], shape_type: str, shape_color: tuple[int], output_path: str ,corner_radius: float = None,  transparency: float = 1.0):
    try:
        print(f"Creating shape canvas of size {canvas_size} with shape {shape_type}")

        if len(shape_color) == 3:
            alpha = int(transparency * 255)
            shape_color = (*shape_color, alpha)
        
        if corner_radius is None:
            corner_radius = 0

        canvas = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(canvas)

        w, h = canvas_size

        shape_type = shape_type.lower()

        if shape_type == "rectangle":
            draw.rounded_rectangle([(0, 0), (w, h)], radius=corner_radius, fill=shape_color)

        elif shape_type == "circle":
            draw.ellipse([(0, 0), (w, h)], fill=shape_color)

        elif shape_type == "triangle":
            # Triangle points (point-up)
            points = [
                (w / 2, 0),   # Top center
                (0, h),       # Bottom left
                (w, h)        # Bottom right
            ]
            draw.polygon(points, fill=shape_color)

        else:
            raise ValueError(f"Shape type '{shape_type}' not supported")

        canvas.save(output_path)

    except Exception as e:
        print(f"Error creating shape canvas: {e}")
        raise RuntimeError(f"Error creating shape canvas: {e}")
