"""Bounded base64 PNGs from the notebook crop exporter."""

import base64
import struct
import zlib

from pydantic import BaseModel, ConfigDict, Field, field_validator

from notebook_tutor.schemas.check import ProblemIn


class InkRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    problem: ProblemIn
    image_base64: str = Field(min_length=1, max_length=4 * 1024 * 1024)

    @field_validator("image_base64")
    @classmethod
    def check_png(cls, encoded: str) -> str:
        png = memoryview(base64.b64decode(encoded, validate=True))
        if len(png) < 57 or png[:16] != b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR":
            raise ValueError("Expected a PNG crop")
        width, height = struct.unpack_from(">II", png, 16)
        if not (0 < width <= 2048 and 0 < height <= 2048):
            raise ValueError("Crop dimensions must be 1–2048 pixels")
        offset = 8
        has_pixels = False
        while offset + 12 <= len(png):
            length, chunk = struct.unpack_from(">I4s", png, offset)
            end = offset + 8 + length
            if (
                end + 4 > len(png)
                or zlib.crc32(png[offset + 4 : end]) != struct.unpack_from(">I", png, end)[0]
            ):
                break
            if chunk == b"IDAT" and length:
                has_pixels = True
            if chunk == b"IEND":
                if not length and has_pixels and end + 4 == len(png):
                    return encoded
                break
            offset = end + 4
        raise ValueError("Invalid PNG chunks")


class InkResponse(BaseModel):
    raw_latex: str
    normalized_latex: str
    backend_id: str
    confidence: float | None = Field(ge=0, le=1)
    flags: list[str]
    needs_confirmation: bool
