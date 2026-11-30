"""Tests for framebuffer.test_pattern."""

import unittest

import PIL.Image

import framebuffer.test_pattern


class TestBuildTestPatternImage(unittest.TestCase):
    def test_matches_requested_dimensions(self):
        image = framebuffer.test_pattern.build_test_pattern_image(640, 480)
        self.assertEqual(image.size, (640, 480))
        self.assertEqual(image.mode, "RGB")

    def test_white_border_pixels(self):
        image = framebuffer.test_pattern.build_test_pattern_image(80, 60)
        self.assertEqual(image.getpixel((0, 0)), (255, 255, 255))
        self.assertEqual(image.getpixel((79, 59)), (255, 255, 255))

    def test_leftmost_bar_is_white(self):
        image = framebuffer.test_pattern.build_test_pattern_image(80, 60)
        self.assertEqual(image.getpixel((5, 30)), (255, 255, 255))


if __name__ == "__main__":
    unittest.main()