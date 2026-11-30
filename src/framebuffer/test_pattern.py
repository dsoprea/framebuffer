"""Full-screen test patterns for framebuffer bring-up."""

import PIL.Image

# SMPTE-style vertical bars (left to right).
_TEST_BAR_COLORS = (
    (255, 255, 255),
    (255, 255, 0),
    (0, 255, 255),
    (0, 255, 0),
    (255, 0, 255),
    (255, 0, 0),
    (0, 0, 255),
    (0, 0, 0),
)


def build_test_pattern_image(width: int, height: int) -> PIL.Image.Image:
    """Return an RGB image with vertical color bars and a thin border."""
    image = PIL.Image.new("RGB", (width, height), (0, 0, 0))
    pixels = image.load()

    # Draw eight equal-width vertical color bars.
    bar_count = len(_TEST_BAR_COLORS)
    bar_width = max(1, width // bar_count)

    for bar_index in range(bar_count):
        color = _TEST_BAR_COLORS[bar_index]
        x_start = bar_index * bar_width
        if bar_index == bar_count - 1:
            x_end = width
        else:
            x_end = min(x_start + bar_width, width)

        if x_start >= width:
            break

        for y_coordinate in range(height):
            for x_coordinate in range(x_start, x_end):
                pixels[x_coordinate, y_coordinate] = color

    # White one-pixel border for overscan / alignment checks.
    for x_coordinate in range(width):
        pixels[x_coordinate, 0] = (255, 255, 255)
        pixels[x_coordinate, height - 1] = (255, 255, 255)

    for y_coordinate in range(height):
        pixels[0, y_coordinate] = (255, 255, 255)
        pixels[width - 1, y_coordinate] = (255, 255, 255)

    return image