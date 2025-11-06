from image_utils import (
    load_image,
    save_image,
    remove_background,
    resize_image,
    rotate_image,
    adjust_brightness,
    adjust_contrast,
    crop_image,
)


def enhance_image(
    input_path: str,
    output_path: str,
    remove_bg: bool = False,
    resize_dimensions: tuple[int, int] = None,
    brightness_factor: float = None,
    contrast_factor: float = None,
    rotation_angle: float = None,
    crop_shape: str = "rectangle",
    crop_dimensions: tuple[int, int, int, int] = None,
    corner_radius: float = None,
):
    img = load_image(input_path)
    
    if remove_bg:
        img = remove_background(img)
        
    if resize_dimensions is not None:
        img = resize_image(img, resize_dimensions)
    
    if brightness_factor is not None:
        img = adjust_brightness(img, brightness_factor)
            
    if contrast_factor is not None:
        img = adjust_contrast(img, contrast_factor)
    
    if rotation_angle is not None:
        img = rotate_image(img, rotation_angle)

    if crop_shape is not None or crop_dimensions is not None:
        img = crop_image(img, crop_shape, crop_dimensions, corner_radius)
    
    # save the final image
    print(f"Saving enhanced image...{output_path}")
    save_image(img, output_path)
