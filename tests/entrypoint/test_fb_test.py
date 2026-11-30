"""Tests for fb_test entrypoint."""

import unittest
import unittest.mock

import framebuffer.entrypoint.fb_test


class TestWaitForAnyKey(unittest.TestCase):
    def test_non_tty_reads_one_byte(self):
        mock_stdin = unittest.mock.MagicMock()
        mock_stdin.fileno.return_value = 0
        mock_stdin.read.return_value = "x"

        with unittest.mock.patch("os.isatty", return_value=False):
            with unittest.mock.patch(
                    "framebuffer.entrypoint.fb_test.sys.stdin",
                    mock_stdin):
                framebuffer.entrypoint.fb_test._wait_for_any_key()

        mock_stdin.read.assert_called_once_with(1)

    def test_tty_uses_raw_mode(self):
        with unittest.mock.patch("os.isatty", return_value=True):
            with unittest.mock.patch("termios.tcgetattr", return_value=[]):
                with unittest.mock.patch("termios.tcsetattr") as mock_restore:
                    with unittest.mock.patch("tty.setraw"):
                        with unittest.mock.patch("os.read", return_value=b"a"):
                            framebuffer.entrypoint.fb_test._wait_for_any_key()

                        mock_restore.assert_called_once()


class TestFbTestMain(unittest.TestCase):
    def test_writes_pattern_and_waits_for_key(self):
        mock_backend = unittest.mock.Mock()
        mock_backend.configure_mock(width=4, height=3, bits_per_pixel=32)

        with unittest.mock.patch(
                "sys.argv",
                ["fb_test", "/dev/fb0"]):
            with unittest.mock.patch(
                    "framebuffer.linux_backend.LinuxFramebufferBackend",
                    return_value=mock_backend):
                with unittest.mock.patch.object(
                        framebuffer.fb.Framebuffer,
                        "write_image") as mock_write_image:
                    with unittest.mock.patch(
                            "framebuffer.entrypoint.fb_test._wait_for_any_key") as mock_wait:
                        framebuffer.entrypoint.fb_test.main()

        mock_backend.close.assert_called_once()
        mock_write_image.assert_called_once()
        mock_wait.assert_called_once()


if __name__ == "__main__":
    unittest.main()