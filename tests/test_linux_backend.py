"""Tests for framebuffer.linux_backend."""

import unittest
from unittest import mock

import framebuffer.linux_backend


class TestLinuxFramebufferBackendValidation(unittest.TestCase):
    def test_rejects_non_framebuffer_path(self):
        with self.assertRaises(ValueError):
            framebuffer.linux_backend.LinuxFramebufferBackend("/tmp/not-fb")


class TestLinuxFramebufferBackendSyncGeometry(unittest.TestCase):
    def test_sync_geometry_remaps_when_virtual_size_changes(self):
        virtual_sizes = ["1920,1080\n", "1280,720\n"]
        geometry_pass = [0]
        mmap_lengths: list[int] = []
        mapped_close_count = [0]

        def fake_open(path, mode="r", *_args, **_kwargs):
            if "virtual_size" in path:
                content = virtual_sizes[geometry_pass[0]]
                return mock.mock_open(read_data=content)()
            if "bits_per_pixel" in path:
                geometry_pass[0] += 1
                return mock.mock_open(read_data="32\n")()
            raise AssertionError("unexpected open: {0}".format(path))

        class FakeMmap:
            def __init__(self, _fd, length, *_args, **_kwargs):
                mmap_lengths.append(length)

            def close(self) -> None:
                mapped_close_count[0] += 1

            def __setitem__(self, _key, _value) -> None:
                return None

        with mock.patch("builtins.open", side_effect=fake_open), \
                mock.patch("os.open", return_value=7), \
                mock.patch("framebuffer.linux_backend.mmap.mmap", FakeMmap):
            backend = framebuffer.linux_backend.LinuxFramebufferBackend("/dev/fb0")

            self.assertEqual(
                (backend.width, backend.height, backend.bits_per_pixel),
                (1920, 1080, 32))
            self.assertEqual(mmap_lengths, [1920 * 1080 * 32 // 8])

            changed = backend.sync_geometry()

            self.assertTrue(changed)
            self.assertEqual((backend.width, backend.height), (1280, 720))
            self.assertEqual(mmap_lengths, [
                1920 * 1080 * 32 // 8,
                1280 * 720 * 32 // 8,
            ])
            self.assertEqual(mapped_close_count[0], 1)

    def test_sync_geometry_returns_false_when_unchanged(self):
        def fake_open(path, *_args, **_kwargs):
            if "virtual_size" in path:
                return mock.mock_open(read_data="640,480\n")()
            if "bits_per_pixel" in path:
                return mock.mock_open(read_data="16\n")()
            raise AssertionError(path)

        class FakeMmap:
            def __init__(self, _fd, _length, *_args, **_kwargs):
                pass

            def close(self) -> None:
                pass

            def __setitem__(self, _key, _value) -> None:
                return None

        with mock.patch("builtins.open", side_effect=fake_open), \
                mock.patch("os.open", return_value=3), \
                mock.patch("framebuffer.linux_backend.mmap.mmap", FakeMmap):
            backend = framebuffer.linux_backend.LinuxFramebufferBackend("/dev/fb1")

        with mock.patch("builtins.open", side_effect=fake_open):
            self.assertFalse(backend.sync_geometry())


if __name__ == "__main__":
    unittest.main()