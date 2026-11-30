"""fb_test — display a test pattern on a Linux framebuffer device."""

import argparse
import os
import sys
import termios
import tty

import framebuffer.config.entrypoint.fb_test
import framebuffer.fb
import framebuffer.linux_backend
import framebuffer.test_pattern


def _wait_for_any_key() -> None:
    """Block until the operator presses any key on stdin."""
    standard_input_fd = sys.stdin.fileno()

    if not os.isatty(standard_input_fd):
        sys.stdin.read(1)

        return

    saved_terminal_attributes = termios.tcgetattr(sys.stdin)

    try:
        tty.setraw(standard_input_fd)
        os.read(standard_input_fd, 1)
    finally:
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, saved_terminal_attributes)


def main() -> None:
    # Parse the framebuffer device path.
    parser = argparse.ArgumentParser(
        prog=framebuffer.config.entrypoint.fb_test.PROG_NAME,
        description=(
            "Display a color-bar test pattern on a Linux framebuffer device. "
            "Press any key to exit."),
    )
    parser.add_argument(
        "device_filepath",
        help="Framebuffer device path (e.g. /dev/fb0)")

    argument_namespace = parser.parse_args()

    backend = \
        framebuffer.linux_backend.LinuxFramebufferBackend(
            argument_namespace.device_filepath)

    try:
        device = framebuffer.fb.Framebuffer(backend)
        pattern_image = \
            framebuffer.test_pattern.build_test_pattern_image(
                device.width,
                device.height)

        device.write_image(pattern_image)

        # Hold the pattern until the operator dismisses it.
        _wait_for_any_key()
    finally:
        backend.close()


if __name__ == "__main__":
    raise SystemExit(main())