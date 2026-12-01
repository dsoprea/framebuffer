"""Linux /dev/fb* backend for framebuffer.fb via vendored libpyfb."""

import framebuffer.external.raspberry_pi.libpyfb


class LibpyfbFramebufferBackend:
    """Adapts libpyfb to the backend contract expected by framebuffer.fb.Framebuffer."""

    def __init__(self, device_path: str) -> None:
        # Open and mmap the platform framebuffer device.
        self._device = \
            framebuffer.external.raspberry_pi.libpyfb.Framebuffer(device_path)

    @property
    def width(self) -> int:
        return self._device.screenx

    @property
    def height(self) -> int:
        return self._device.screeny

    @property
    def bits_per_pixel(self) -> int:
        return self._device.bpp

    def write_frame(self, data: bytes) -> None:
        expected_byte_length = \
            self._device.screenx * self._device.screeny * self._device.bpp // 8
        if len(data) != expected_byte_length:
            raise ValueError(
                "frame data length {actual} does not match framebuffer "
                "{expected}".format(
                    actual=len(data),
                    expected=expected_byte_length))
        self._device.fb[:] = data