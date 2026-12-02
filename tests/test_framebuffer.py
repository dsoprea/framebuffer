"""Tests for the linux-framebuffer package framebuffer module."""

import unittest
import unittest.mock

import numpy
import PIL.Image

import framebuffer.fb


def _make_fb(width: int = 800, height: int = 600, bpp: int = 32) -> tuple:
    """Return a Framebuffer backed by a mock platform backend."""
    mock_frame_buffer = unittest.mock.MagicMock()
    mock_backend = unittest.mock.MagicMock()
    mock_backend.width = width
    mock_backend.height = height
    mock_backend.bits_per_pixel = bpp

    def _write_frame(data: bytes) -> None:
        mock_frame_buffer.seek(0)
        mock_frame_buffer.write(data)

    mock_backend.write_frame = _write_frame
    fb = framebuffer.fb.Framebuffer(mock_backend)

    return fb, mock_frame_buffer


class TestEncode32bpp(unittest.TestCase):
    def setUp(self):
        # 1×1 screen simplifies byte-level assertions.
        self.fb, _ = _make_fb(1, 1, 32)

    def test_pure_red_maps_to_bgrt(self):
        # Red (255,0,0) → B=0, G=0, R=255, T=0
        img = PIL.Image.new("RGB", (1, 1), (255, 0, 0))
        self.assertEqual(self.fb._encode(img), bytes([0, 0, 255, 0]))

    def test_pure_green_maps_to_bgrt(self):
        # Green (0,255,0) → B=0, G=255, R=0, T=0
        img = PIL.Image.new("RGB", (1, 1), (0, 255, 0))
        self.assertEqual(self.fb._encode(img), bytes([0, 255, 0, 0]))

    def test_pure_blue_maps_to_bgrt(self):
        # Blue (0,0,255) → B=255, G=0, R=0, T=0
        img = PIL.Image.new("RGB", (1, 1), (0, 0, 255))
        self.assertEqual(self.fb._encode(img), bytes([255, 0, 0, 0]))

    def test_output_length(self):
        # 4×3 image at 32 bpp → 4 * 3 * 4 bytes
        fb, _ = _make_fb(4, 3, 32)
        img = PIL.Image.new("RGB", (4, 3))
        self.assertEqual(len(fb._encode(img)), 48)


class TestEncode16bpp(unittest.TestCase):
    def setUp(self):
        self.fb, _ = _make_fb(1, 1, 16)

    def _decode(self, data: bytes) -> int:
        # Reconstruct the uint16 value from raw bytes using numpy's native endianness.
        return int(numpy.frombuffer(data, dtype=numpy.uint16)[0])

    def test_pure_red_rgb565(self):
        # Red: r=31 (255>>3), g=0, b=0 → 0xF800
        img = PIL.Image.new("RGB", (1, 1), (255, 0, 0))
        self.assertEqual(self._decode(self.fb._encode(img)), 0xF800)

    def test_pure_green_rgb565(self):
        # Green: r=0, g=63 (255>>2), b=0 → 0x07E0
        img = PIL.Image.new("RGB", (1, 1), (0, 255, 0))
        self.assertEqual(self._decode(self.fb._encode(img)), 0x07E0)

    def test_pure_blue_rgb565(self):
        # Blue: r=0, g=0, b=31 (255>>3) → 0x001F
        img = PIL.Image.new("RGB", (1, 1), (0, 0, 255))
        self.assertEqual(self._decode(self.fb._encode(img)), 0x001F)

    def test_output_length(self):
        # 4×3 image at 16 bpp → 4 * 3 * 2 bytes
        fb, _ = _make_fb(4, 3, 16)
        img = PIL.Image.new("RGB", (4, 3))
        self.assertEqual(len(fb._encode(img)), 24)


class TestClear(unittest.TestCase):
    def test_seeks_and_writes_full_frame(self):
        fb, mock_frame_buffer = _make_fb(4, 3, 32)
        fb.clear()
        mock_frame_buffer.seek.assert_called_once_with(0)
        written = mock_frame_buffer.write.call_args[0][0]
        self.assertEqual(len(written), 4 * 3 * 4)

    def test_16bpp_output_length(self):
        fb, mock_frame_buffer = _make_fb(5, 2, 16)
        fb.clear()
        written = mock_frame_buffer.write.call_args[0][0]
        self.assertEqual(len(written), 5 * 2 * 2)


class TestRequireFramebufferApi(unittest.TestCase):
    def test_raises_when_methods_missing(self):
        class StaleFramebuffer:
            pass

        with self.assertRaises(RuntimeError) as context:
            framebuffer.fb.require_framebuffer_api(
                StaleFramebuffer(),
                "sync_geometry",
                "close")
        self.assertIn("sync_geometry", str(context.exception))

    def test_passes_when_methods_present(self):
        fb = framebuffer.fb.Framebuffer(unittest.mock.MagicMock())
        framebuffer.fb.require_framebuffer_api(fb, "clear", "write_image")


if __name__ == "__main__":
    unittest.main()