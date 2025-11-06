# Frames - Image Processing Library

A Python library for image enhancement, manipulation, and canvas creation with support for various image transformations and custom border designs.

## Features

### Image Enhancement
- **Background Removal**: Remove backgrounds from images using AI-powered segmentation
- **Resize**: Resize images to specific dimensions with high-quality resampling
- **Rotate**: Rotate images by any angle with automatic canvas expansion
- **Brightness & Contrast**: Adjust image brightness and contrast levels
- **Hue Adjustment**: Shift image hue values for color manipulation
- **Crop**: Crop images with support for rectangle, circle, and rounded rectangle shapes

### Canvas Creation
- **Custom Borders**: Create canvases with various border styles:
  - Solid borders: rectangle, circle, ellipse, rounded rectangle
  - Dashed borders: dashed rectangle, dashed circle, dashed ellipse, dashed rounded rectangle
- **Background Canvas**: Create solid color background canvases with transparency support
- **Shape Canvas**: Create filled shape canvases (rectangle, circle, triangle) with customizable colors and transparency

### Image Loading
- Load images from local file paths
- Load images from URLs (HTTP/HTTPS)
- Automatic RGBA conversion for transparency support

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd frames
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Dependencies

- `pillow` - Image processing library
- `rembg` - Background removal using AI models
- `onnxruntime` - Required for rembg model execution

## Usage

### Basic Image Enhancement

```python
from image_enhancer import enhance_image

enhance_image(
    input_path="sample_images/image_1.avif",
    output_path="enhanced_images/output.png",
    remove_bg=True,
    resize_dimensions=(800, 600),
    brightness_factor=1.2,
    contrast_factor=1.1,
    rotation_angle=45,
    crop_shape="rounded_rectangle",
    corner_radius=40
)
```

### Individual Image Operations

```python
from image_utils import (
    load_image, save_image, remove_background,
    resize_image, rotate_image, adjust_brightness,
    adjust_contrast, crop_image, adjust_hue
)

# Load an image
img = load_image("path/to/image.png")  # or from URL: "https://example.com/image.png"

# Apply transformations
img = remove_background(img)
img = resize_image(img, (800, 600))
img = rotate_image(img, 45)
img = adjust_brightness(img, 1.2)
img = adjust_contrast(img, 1.1)
img = adjust_hue(img, 0.5)  # 0.0 to 1.0 (0-360 degree shift)
img = crop_image(img, "circle", None, None)

# Save the result
save_image(img, "output.png")
```

### Canvas Creation

#### Custom Borders

```python
from image_utils import create_canvas_with_custom_border

# Solid rectangle border
create_canvas_with_custom_border(
    canvas_size=(400, 300),
    border_width=10,
    border_color=(255, 0, 0, 255),  # RGBA
    border_type="rectangle",
    corner_radius=0,
    dash_length=0,
    output_path="output.png",
    transparency=1.0
)

# Dashed circle border
create_canvas_with_custom_border(
    canvas_size=(400, 400),
    border_width=6,
    border_color=(0, 255, 0, 255),
    border_type="dashed_circle",
    corner_radius=0,
    dash_length=14,
    output_path="output.png",
    transparency=1.0
)

# Rounded rectangle with dashed border
create_canvas_with_custom_border(
    canvas_size=(500, 300),
    border_width=6,
    border_color=(255, 128, 0, 255),
    border_type="dashed_rounded_rectangle",
    corner_radius=40,
    dash_length=12,
    output_path="output.png",
    transparency=1.0
)
```

#### Background Canvas

```python
from image_utils import create_background_canvas

create_background_canvas(
    canvas_size=(500, 500),
    background_color=(255, 0, 0, 255),  # RGBA
    output_path="background.png",
    transparency=0.8
)
```

#### Shape Canvas

```python
from image_utils import create_shape_canvas

# Create a filled circle
create_shape_canvas(
    canvas_size=(400, 400),
    shape_type="circle",
    shape_color=(100, 200, 150),  # RGB (alpha added via transparency)
    output_path="shape.png",
    corner_radius=None,
    transparency=0.7
)
```

## API Reference

### Image Enhancement Functions

#### `enhance_image(input_path, output_path, ...)`
High-level function to apply multiple transformations to an image.

**Parameters:**
- `input_path` (str): Path to input image or URL
- `output_path` (str): Path to save enhanced image
- `remove_bg` (bool): Remove background (default: False)
- `resize_dimensions` (tuple): Target (width, height) or None
- `brightness_factor` (float): Brightness multiplier (1.0 = original)
- `contrast_factor` (float): Contrast multiplier (1.0 = original)
- `rotation_angle` (float): Rotation angle in degrees
- `crop_shape` (str): "rectangle", "circle", or "rounded_rectangle"
- `crop_dimensions` (tuple): (left, top, right, bottom) or None
- `corner_radius` (float): Corner radius for rounded shapes

### Image Utility Functions

#### `load_image(source)`
Load an image from a file path or URL. Returns a PIL Image in RGBA mode.

#### `save_image(img, path=None)`
Save a PIL Image. If path is None, generates a random filename.

#### `remove_background(img)`
Remove background from an image using AI segmentation.

#### `resize_image(img, dimensions)`
Resize image to specified (width, height) dimensions.

#### `rotate_image(img, angle)`
Rotate image by specified angle in degrees.

#### `adjust_brightness(img, factor)`
Adjust brightness (0.0 = black, 1.0 = original, >1.0 = brighter).

#### `adjust_contrast(img, factor)`
Adjust contrast (0.0 = gray, 1.0 = original, >1.0 = more contrast).

#### `adjust_hue(img, factor)`
Adjust hue shift (0.0-1.0, representing 0-360 degree shift).

#### `crop_image(img, crop_shape, crop_dimensions, corner_radius)`
Crop image with specified shape and dimensions.

### Canvas Functions

#### `create_canvas_with_custom_border(canvas_size, border_width, border_color, border_type, corner_radius, dash_length, output_path, transparency)`
Create a transparent canvas with a custom border.

**Border Types:**
- `"rectangle"`, `"circle"`, `"ellipse"`, `"rounded_rectangle"`
- `"dashed_rectangle"`, `"dashed_circle"`, `"dashed_ellipse"`, `"dashed_rounded_rectangle"`

#### `create_background_canvas(canvas_size, background_color, output_path, transparency)`
Create a solid color background canvas.

#### `create_shape_canvas(canvas_size, shape_type, shape_color, output_path, corner_radius, transparency)`
Create a filled shape canvas. Supported shapes: `"rectangle"`, `"circle"`, `"triangle"`.

## Examples

See `main.py` for example usage of canvas creation with various border types.

See `test.py` for comprehensive examples of all image enhancement features.

## Output

Enhanced images are saved to the `enhanced_images/` directory by default. Test outputs are saved to `full_test_output/` when running the test script.


