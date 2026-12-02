"""Platform-agnostic framebuffer encoding and surface writes via an injected backend."""

import numpy
import PIL.Image


class Framebuffer:
    def __init__(self, backend) -> None:
        # Caller supplies width, height, bits_per_pixel, and write_frame (platform I/O).
        self._backend = backend

    @property
    def width(self) -> int:
        return self._backend.width

    @property
    def height(self) -> int:
        return self._backend.height

    def _encode(self, img: PIL.Image.Image) -> bytes:
        # Convert image to a numpy array for vectorised pixel manipulation.
        arr = numpy.array(img, dtype=numpy.uint8)
        bits_per_pixel = self._backend.bits_per_pixel

        if bits_per_pixel == 32:
            # 32 bpp: typical Linux framebuffer byte order B, G, R, T.
            out = numpy.zeros((self.height, self.width, 4), dtype=numpy.uint8)
            out[:, :, 0] = arr[:, :, 2]  # B
            out[:, :, 1] = arr[:, :, 1]  # G
            out[:, :, 2] = arr[:, :, 0]  # R
            return out.tobytes()
        else:
            # 16 bpp: pack channels into RGB565 — 5 bits red, 6 bits green, 5 bits blue.
            r = arr[:, :, 0].astype(numpy.uint16)
            g = arr[:, :, 1].astype(numpy.uint16)
            b = arr[:, :, 2].astype(numpy.uint16)
            pixels = ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3)
            return pixels.tobytes()

    def write_image(self, img: PIL.Image.Image) -> None:
        """Encode a full-screen RGB image and write it to the mmap buffer."""

        data = self._encode(img)
        self._backend.write_frame(data)

    def sync_geometry(self) -> bool:
        """Re-read backend geometry when supported; return True if dimensions changed."""
        sync = getattr(self._backend, "sync_geometry", None)
        if sync is None:
            return False

        return bool(sync())

    def close(self) -> None:
        close = getattr(self._backend, "close", None)
        if close is not None:
            close()

    def clear(self) -> None:
        # Fill the framebuffer with black using the same encoding path as display_image.
        blank = PIL.Image.new("RGB", (self.width, self.height), (0, 0, 0))
        self.write_image(blank)


def require_framebuffer_api(
        framebuffer_device: Framebuffer,
        *method_names: str) -> None:
    """Raise RuntimeError when Framebuffer is missing expected methods (stale install)."""

    missing = tuple(
        name for name in method_names
        if not hasattr(framebuffer_device, name))
    if not missing:
        return

    raise RuntimeError(
        "installed linux-framebuffer is outdated (missing "
        + ", ".join(missing)
        + "); reinstall vendor/framebuffer or: pip install -U -e vendor/framebuffer")