"""Linux /dev/fb* device backend for framebuffer.fb.Framebuffer."""

import mmap
import os
import re


_FB_DEVICE_PATTERN = re.compile(r"^/dev/fb(\d+)$")


def _read_sysfs_geometry(framebuffer_index: str) -> tuple[int, int, int]:
    sys_prefix = os.path.join(
        "/sys/class/graphics",
        "fb{0}".format(framebuffer_index))

    virtual_size_filepath = os.path.join(sys_prefix, "virtual_size")
    with open(virtual_size_filepath) as virtual_size_file:
        size_text = virtual_size_file.read().strip()

    width_text, height_text = size_text.split(",")
    width = int(width_text)
    height = int(height_text)

    bits_per_pixel_filepath = os.path.join(sys_prefix, "bits_per_pixel")
    with open(bits_per_pixel_filepath) as bits_per_pixel_file:
        bits_per_pixel = int(bits_per_pixel_file.read().strip())

    return width, height, bits_per_pixel


class LinuxFramebufferBackend:
    """Open a Linux framebuffer device and write full frames via mmap."""

    def __init__(self, device_filepath: str) -> None:
        match = _FB_DEVICE_PATTERN.match(device_filepath)
        if match is None:
            raise ValueError(
                "device_filepath must be a Linux framebuffer path "
                "(e.g. /dev/fb0), got {path!r}".format(path=device_filepath))

        self._framebuffer_index = match.group(1)
        self._device_filepath = device_filepath
        width, height, bits_per_pixel = _read_sysfs_geometry(
            self._framebuffer_index)
        self._width = width
        self._height = height
        self._bits_per_pixel = bits_per_pixel

        self._file_descriptor = os.open(device_filepath, os.O_RDWR)
        self._mapped_frame = self._mmap_frame_buffer()

    def _frame_byte_length(self) -> int:
        return self._width * self._height * self._bits_per_pixel // 8

    def _mmap_frame_buffer(self) -> mmap.mmap:
        return mmap.mmap(
            self._file_descriptor,
            self._frame_byte_length(),
            mmap.MAP_SHARED,
            mmap.PROT_WRITE | mmap.PROT_READ,
            offset=0)

    @property
    def width(self) -> int:
        return self._width

    @property
    def height(self) -> int:
        return self._height

    @property
    def bits_per_pixel(self) -> int:
        return self._bits_per_pixel

    def sync_geometry(self) -> bool:
        """Re-read sysfs; remap when virtual size or bpp changed. Returns True if updated."""
        width, height, bits_per_pixel = _read_sysfs_geometry(
            self._framebuffer_index)
        if (
                width,
                height,
                bits_per_pixel) == (
                    self._width,
                    self._height,
                    self._bits_per_pixel):
            return False

        self._mapped_frame.close()
        self._width = width
        self._height = height
        self._bits_per_pixel = bits_per_pixel
        self._mapped_frame = self._mmap_frame_buffer()
        return True

    def write_frame(self, data: bytes) -> None:
        """Write raw pixel bytes for the full screen."""
        expected_byte_length = self._frame_byte_length()
        if len(data) != expected_byte_length:
            raise ValueError(
                "frame data length {actual} does not match framebuffer "
                "{expected}".format(
                    actual=len(data),
                    expected=expected_byte_length))
        self._mapped_frame[:] = data

    def close(self) -> None:
        """Release mmap and the device file descriptor."""
        self._mapped_frame.close()
        os.close(self._file_descriptor)