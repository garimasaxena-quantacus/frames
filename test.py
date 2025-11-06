import os
from PIL import Image
from image_utils import (
    load_image, save_image, remove_background,
    resize_image, rotate_image, crop_image,
    adjust_brightness, adjust_contrast, create_canvas_with_custom_border,
    create_background_canvas, create_shape_canvas, adjust_hue
)


def main():
    output_folder = "full_test_output"
    os.makedirs(output_folder, exist_ok=True)
    input = "sample_images/image_1.avif"
    input = load_image(input)
    

    print("\n=== Creating base image ===")
    img = Image.new("RGBA", (400, 300), (120, 120, 220, 255))
    img.save(os.path.join(output_folder, "base.png"))
    
    # RESIZE TESTS
    
    print("\n=== Testing Resizes ===")
    
    resize_dimensions = [(50, 50), (100, 75), (200, 150), (400, 300), (800, 600)]
    resize_folder = os.path.join(output_folder, "resize")
    os.makedirs(resize_folder, exist_ok=True)
    
    for dims in resize_dimensions:
        result = resize_image(input, dims)
        result.save(os.path.join(resize_folder, f"resize_{dims[0]}x{dims[1]}.png"))
    
    
    # BG REMOVE TESTS
    
    print("\n=== Testing Background Removal ===")
    
    bg_remove_folder = os.path.join(output_folder, "bg_remove")
    os.makedirs(bg_remove_folder, exist_ok=True)
    
    result = remove_background(input)
    result.save(os.path.join(bg_remove_folder, "bg_removed_1.png"))
    
    input2 = load_image("sample_images/image_2.avif")
    result2 = remove_background(input2)
    result2.save(os.path.join(bg_remove_folder, "bg_removed_2.png"))


    # ROTATION TESTS

    print("\n=== Testing Rotations ===")
    rotation_angles = [0, 45, 90, 120, 180, 220, 270, 300, 359]

    rot_folder = os.path.join(output_folder, "rotate")
    os.makedirs(rot_folder, exist_ok=True)

    for angle in rotation_angles:
        result = rotate_image(input, angle)
        result.save(os.path.join(rot_folder, f"rotate_{angle}.png"))


    # CROP TESTS

    print("\n=== Testing Crop Variations ===")

    crop_shapes = ["rectangle", "circle", "rounded_rectangle"]

    center_box = (100, 50, 300, 250)

    crop_folder = os.path.join(output_folder, "crop")
    os.makedirs(crop_folder, exist_ok=True)

    for shape in crop_shapes:
        result_full = crop_image(input, shape, None, 40 if shape == "rounded_rectangle" else None)
        result_full.save(os.path.join(crop_folder, f"{shape}_full.png"))

        result_center = crop_image(input, shape, center_box, 40 if shape == "rounded_rectangle" else None)
        result_center.save(os.path.join(crop_folder, f"{shape}_center.png"))


    # BRIGHTNESS & CONTRAST TESTS

    print("\n=== Testing Brightness & Contrast ===")

    brightness_values = [0.5, 1.0, 1.5, 2.0]
    contrast_values = [0.5, 1.0, 1.5, 2.0]

    bc_folder = os.path.join(output_folder, "brightness_contrast")
    os.makedirs(bc_folder, exist_ok=True)

    bright_folder = os.path.join(bc_folder, "brightness")
    os.makedirs(bright_folder, exist_ok=True)

    contrast_folder = os.path.join(bc_folder, "contrast")
    os.makedirs(contrast_folder, exist_ok=True)

    for val in brightness_values:
        result = adjust_brightness(input, val)
        result.save(os.path.join(bright_folder, f"brightness_{val}.png"))
        print(f"→ Brightness factor {val}")

    for val in contrast_values:
        result = adjust_contrast(input, val)
        result.save(os.path.join(contrast_folder, f"contrast_{val}.png"))
        print(f"→ Contrast factor {val}")


    # BORDER TESTS (Using create_canvas_with_custom_border)

    print("\n=== Testing Borders ===")

    border_variations = [
        ("rectangle", 6, (255, 0, 0, 255), 0, 0),
        ("circle", 6, (255, 0, 0, 255), 0, 0),
        ("ellipse", 6, (255, 0, 0, 255), 0, 0),
        ("rounded_rectangle", 6, (255, 128, 0, 255), 40, 0),

        ("dashed_rectangle", 6, (255, 0, 0, 255), 0, 12),
        ("dashed_circle", 6, (255, 0, 0, 255), 0, 14),
        ("dashed_ellipse", 6, (255, 0, 0, 255), 0, 14),
        ("dashed_rounded_rectangle", 6, (255, 128, 0, 255), 40, 12),
    ]

    border_folder = os.path.join(output_folder, "borders")
    os.makedirs(border_folder, exist_ok=True)

    canvas_size = (500, 400)  

    for border_type, width, color, radius, dash_length in border_variations:
        output_path = os.path.join(
            border_folder,
            f"{border_type}_w{width}_dash{dash_length}.png"
        )

        print(f"Creating border: {border_type} (width={width}, dash={dash_length})")

        create_canvas_with_custom_border(
            canvas_size=canvas_size,
            border_width=width,
            border_color=color,
            transparency=1.0,
            border_type=border_type,
            corner_radius=radius,
            dash_length=dash_length,
            output_path=output_path
        )
        
    
    # BACKGROUND CANVAS TESTS
    
    bg_folder = os.path.join(output_folder, "background")
    os.makedirs(bg_folder, exist_ok=True)
    
    print("\n=== Testing given color canvas ===")
    
    colors = [(255, 0, 0, 255), (0, 255, 0, 255), (0, 0, 255, 255), (255, 255, 0, 255)]
    canvas_size = (500, 500)  
    
    for idx, color in enumerate(colors):
        output_path = os.path.join(bg_folder, f"color_{idx}.png")
        create_background_canvas(canvas_size, color, output_path)



    # SHAPE CANVAS TESTS
    
    shape_folder = os.path.join(output_folder, "shapes")
    os.makedirs(shape_folder, exist_ok=True)
    
    print("\n=== Testing shape canvas creation ===")

    shapes = ["rectangle", "circle", "triangle"]
    canvas_size = (400, 400)
    shape_color = (100, 200, 150)
    transparency = 0.4
    
    for shape in shapes:
        output_path = os.path.join(shape_folder, f"{shape}.png")
        create_shape_canvas(canvas_size, shape, shape_color, output_path=output_path, corner_radius=None, transparency=transparency)
        


   
    # HUE ADJUSTMENT TESTS
    hue_folder = os.path.join("test_output", "hue_adjustment")
    os.makedirs(hue_folder, exist_ok=True)
    
    print("\n=== Testing Hue Adjustment ===")
    
    hue_factors = [0.0, 0.25, 0.5, 0.75, 1.0] # 0, 90, 180, 270, 360 degree shifts
    for factor in hue_factors:
        result = adjust_hue(input, factor)
        result.save(f"test_hue_{factor}.png")
        print(f" Hue factor {factor}")
        

    print("\n ALL variations tested successfully!")
    print(f" Output saved to: {output_folder}")
    
if __name__ == "__main__":
    main()
