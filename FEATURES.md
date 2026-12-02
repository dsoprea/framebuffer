# FEATURES

## Console tools

| Command | Description |
|---|---|
| `fb_test <device_filepath>` | Draw an eight-bar color test pattern with a white border on the given Linux framebuffer device (e.g. `/dev/fb0`). The process exits after any key is pressed on stdin. |

## Library

- Encode full-screen RGB PIL images to 16- or 32-bit framebuffer pixels and write them through an injected backend (`framebuffer.fb.Framebuffer`).
- Linux mmap backend for `/dev/fb*` devices (`framebuffer.linux_backend.LinuxFramebufferBackend`), including `sync_geometry()` when HDMI or kernel mode changes.
- `framebuffer.fb.require_framebuffer_api` for detecting stale editable installs.
- Test pattern builder (`framebuffer.test_pattern.build_test_pattern_image`).