"""Validate application binaries and generate board-specific OTA manifests."""
import hashlib
import json
import re
from pathlib import Path

REPOSITORY = "onewiretechnology-coder/HASKE-CODE-REMOTE-UPDATE"


def manifest(board: str, binary: bytes) -> dict:
    if board not in ("esp32", "esp8266"):
        raise ValueError("Unsupported board")
    if not 32 <= len(binary) <= 4 * 1024 * 1024 or binary[0] != 0xE9:
        raise ValueError("Use an Arduino application .bin, not a merged image or filesystem")
    if board == "esp32" and (binary[12] != 0 or binary[13] != 0):
        raise ValueError("Only classic ESP32 is supported, not ESP32-S2/S3/C3")
    matches = set(re.findall(rb"haske-" + board.encode() + rb"-([0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3})\x00", binary))
    if len(matches) != 1:
        raise ValueError("Binary must contain exactly one HASKE version for the correct board")
    return {
        "board": board,
        "version": matches.pop().decode(),
        "size": len(binary),
        "md5": hashlib.md5(binary).hexdigest(),
        # Content-addressed binaries avoid manifest/binary mismatches during uploads.
        "file": hashlib.sha256(binary).hexdigest() + ".bin",
    }


def build(root: Path) -> None:
    for board in ("esp32", "esp8266"):
        source = root / "firmware" / f"{board}.bin"
        if not source.exists():
            continue
        binary = source.read_bytes()
        data = manifest(board, binary)
        destination = root / "firmware" / board
        destination.mkdir(parents=True, exist_ok=True)
        (destination / data["file"]).write_bytes(binary)
        (destination / "manifest.json").write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    build(Path.cwd())