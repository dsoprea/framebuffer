# linux-framebuffer

Platform-agnostic library for encoding RGB images and writing raw pixel bytes to a framebuffer through an injected backend.

## Install

```
pip install -e .
```

## Backend contract

Implement a backend with:

- `width` (int)
- `height` (int)
- `bits_per_pixel` (int): 16 or 32
- `write_frame(data: bytes)` — write raw pixel bytes for the full screen

Optional:

- `sync_geometry() -> bool` — re-read display size when the kernel changes mode
- `close()` — release mmap and device fd

## Usage

```
import framebuffer.fb
import framebuffer.linux_backend

backend = framebuffer.linux_backend.LinuxFramebufferBackend("/dev/fb0")
device = framebuffer.fb.Framebuffer(backend)
device.write_image(prepared_rgb_image)  # PIL Image, full screen RGB
device.clear()
device.close()
```

| Module | Role |
|---|---|
| `framebuffer.fb` | Pixel encoding (16/32 bpp), `clear`, `write_image`, `sync_geometry` |
| `framebuffer.linux_backend` | Linux mmap backend (sysfs geometry, optional resize sync) |

EXIF handling, letterboxing, slideshow footer gutters, and `display_image` live in the sibling **loadframebuffer** package (`lfb`).

## fb_test

After `pip install -e .`, display a test pattern and exit when any key is pressed:

```
fb_test /dev/fb0
```

## Tests

```
python -m unittest discover -v tests/
```

Tests use a mock backend and do not require hardware.