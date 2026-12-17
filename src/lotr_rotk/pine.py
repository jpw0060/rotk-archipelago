"""Minimal PCSX2 PINE client (unix socket on macOS/Linux). Reads only."""
import os
import socket
import struct
import sys

GAME_ID = "SLES-52017"


def socket_path() -> str:
    if sys.platform == "darwin":
        return os.path.join(os.environ.get("TMPDIR", "/tmp"), "pcsx2.sock")
    return os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "pcsx2.sock")


class Pine:
    def __init__(self, slot: int = 28011):
        self.sock = None

    def connect(self) -> bool:
        self.close()
        try:
            s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            s.settimeout(3)
            s.connect(socket_path())
            self.sock = s
            return True
        except OSError:
            self.sock = None
            return False

    def close(self) -> None:
        if self.sock:
            try:
                self.sock.close()
            except OSError:
                pass
        self.sock = None

    def _recv(self, n: int) -> bytes:
        data = b""
        while len(data) < n:
            chunk = self.sock.recv(n - len(data))
            if not chunk:
                raise ConnectionError("PINE closed")
            data += chunk
        return data

    def _call(self, body: bytes) -> bytes:
        self.sock.sendall(struct.pack("<I", len(body) + 4) + body)
        total, = struct.unpack("<I", self._recv(4))
        reply = self._recv(total - 4)
        if reply[0] != 0:
            raise ConnectionError("PINE call failed")
        return reply[1:]

    def game_id(self) -> str:
        data = self._call(bytes([0xC]))
        return data[4:].rstrip(b"\0").decode(errors="replace")

    def read32_many(self, addrs: list[int]) -> list[int]:
        body = b"".join(struct.pack("<BI", 2, a) for a in addrs)
        data = self._call(body)
        return list(struct.unpack("<%dI" % len(addrs), data[:4 * len(addrs)]))

    def write32(self, addr: int, value: int) -> None:
        self._call(struct.pack("<BII", 6, addr, value))
