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

## Usage

```
import framebuffer.fb

backend = ...  # your platform backend
device = framebuffer.fb.Framebuffer(backend)
device.write_image(prepared_rgb_image)  # PIL Image, full screen RGB
device.clear()
```

| Module | Role |
|---|---|
| `framebuffer.fb` | Pixel encoding (16/32 bpp), `clear`, `write_image` |
| `framebuffer.linux_backend` | Linux mmap backend (sysfs geometry) |
| `framebuffer.adapter` | libpyfb-backed backend (`LibpyfbFramebufferBackend`) |
| `framebuffer.external.raspberry_pi.libpyfb` | Vendored [libpyfb](https://github.com/raspiduino/libpyfb) |

EXIF handling, letterboxing, slideshow footer gutters, and `display_image` live in the sibling **loadframebuffer** package (`lfb`).

[photoframebuffer](https://github.com/dsoprea/photoframebuffer) uses `framebuffer.adapter.LibpyfbFramebufferBackend` for Pi slideshow/show CLIs.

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