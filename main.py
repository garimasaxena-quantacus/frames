import os
from random import randint
from image_enhancer import enhance_image
from image_utils import create_canvas_with_custom_border

def main():
    output_folder = "enhanced_images"
    os.makedirs(output_folder, exist_ok=True)
    

    try:
        print("Starting image enhancement...")
        enhance_image(
            input_path="sample_images/image_1.avif",
            output_path=os.path.join(output_folder, f"output_{randint(1,100)}_border_draw.png"),
            remove_bg=False,
            resize_dimensions=None,
            brightness_factor=None, # 0.0 (black), 1.0 (original), > 1.0 (enhanced)
            contrast_factor=None,    # 0.0 (gray), 1.0 (original), > 1.0 (enhanced)
            rotation_angle=None,     # Rotation angle in degrees
            crop_shape=None,
            crop_dimensions=None, # left, top, right, bottom
            corner_radius=None,
        )
        
        
        create_canvas_with_custom_border(
            canvas_size=(400, 400),
            border_width=10,
            border_color=(255, 0, 0, 255),
            border_type="circle",
            corner_radius=40,
            dash_length=14,
            output_path=os.path.join(output_folder, "test.png")
        )   
        
        # -------------- Testing solid borders -------------
        
        # Solid rectangle
        create_canvas_with_custom_border((400, 300), 10, (255,0,0,255), "rectangle", 0, 0, os.path.join(output_folder, "solid_rect.png"))
        
        # Solid circle
        create_canvas_with_custom_border((400, 400), 10, (0,255,0,255), "circle", 0, 0, os.path.join(output_folder, "solid_circle.png"))
        
        # Solid ellipse
        create_canvas_with_custom_border((500, 300), 10, (0,0,255,255), "ellipse", 0, 0, os.path.join(output_folder, "solid_ellipse.png"))
        
        # Solid rounded rectangle
        create_canvas_with_custom_border((500, 300), 10, (255,128,0,255), "rounded_rectangle", 40, 0, os.path.join(output_folder, "solid_round_rect.png"))
        
        
        # ------------- Testing dashed borders -------------
        
        # Dashed rectangle
        create_canvas_with_custom_border((400, 300), 6, (255,0,0,255), "dashed_rectangle", 0, 12, os.path.join(output_folder, "dashed_rect.png"))

        # Dashed circle
        create_canvas_with_custom_border((400, 400), 6, (0,255,0,255), "dashed_circle", 0, 14, os.path.join(output_folder, "dashed_circle.png"))

        # Dashed ellipse
        create_canvas_with_custom_border((500, 300), 6, (0,0,255,255), "dashed_ellipse", 0, 14, os.path.join(output_folder, "dashed_ellipse.png"))

        # Dashed rounded rectangle
        create_canvas_with_custom_border((500, 300), 6, (255,128,0,255), "dashed_rounded_rectangle", 40, 12, os.path.join(output_folder, "dashed_round_rect.png"))

        
        
        
    except Exception as e:
        print(f"Failed to enhance image: {e}")
        raise RuntimeError(f"Failed to enhance image: {e}")
        
    
if __name__ == "__main__":
    main()
