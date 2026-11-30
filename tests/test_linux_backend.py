"""Tests for framebuffer.linux_backend."""

import unittest

import framebuffer.linux_backend


class TestLinuxFramebufferBackendValidation(unittest.TestCase):
    def test_rejects_non_framebuffer_path(self):
        with self.assertRaises(ValueError):
            framebuffer.linux_backend.LinuxFramebufferBackend("/tmp/not-fb")


if __name__ == "__main__":
    unittest.main()