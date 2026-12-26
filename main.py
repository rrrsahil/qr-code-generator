"""QR Code Generator business logic and CLI entrypoint."""

from __future__ import annotations

import io
import re
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import qrcode
from PIL import ImageColor
from qrcode.exceptions import DataOverflowError

DEFAULT_OUTPUT_DIR = Path("output")
SUPPORTED_FORMATS = ("png", "jpg")
MIME_TYPES = {
    "png": "image/png",
    "jpg": "image/jpeg",
}
ERROR_CORRECTION_LEVELS = {
    "L": qrcode.constants.ERROR_CORRECT_L,
    "M": qrcode.constants.ERROR_CORRECT_M,
    "Q": qrcode.constants.ERROR_CORRECT_Q,
    "H": qrcode.constants.ERROR_CORRECT_H,
}

MIN_BOX_SIZE = 1
MAX_BOX_SIZE = 40
MIN_BORDER = 0
MAX_BORDER = 20
MAX_QR_DATA_LENGTH = 2953

_INVALID_FILENAME_CHARS = re.compile(r'[<>:"/\\|?*\x00-\x1f]')


def validate_qr_input(data: str) -> tuple[bool, str, str]:
    """Validate text or URL input for QR code generation.

    Returns a tuple of (is_valid, input_type, message) where input_type is
    one of "url", "text", or "invalid".
    """
    if not isinstance(data, str):
        return False, "invalid", "Input must be a text string."

    cleaned = data.strip()
    if not cleaned:
        return False, "invalid", "Please enter a URL or text to generate a QR code."

    if len(cleaned.encode("utf-8")) > MAX_QR_DATA_LENGTH:
        return (
            False,
            "invalid",
            f"Input is too long for a standard QR code (max {MAX_QR_DATA_LENGTH} bytes).",
        )

    lowered = cleaned.lower()
    looks_like_url = "://" in cleaned or lowered.startswith(("http:", "https:"))

    if looks_like_url:
        parsed = urlparse(cleaned)
        if parsed.scheme.lower() not in ("http", "https") or not parsed.netloc:
            return (
                False,
                "invalid",
                "Invalid URL! Please enter a valid HTTP/HTTPS URL (e.g., https://example.com).",
            )
        if any(ch.isspace() for ch in parsed.netloc):
            return (
                False,
                "invalid",
                "Invalid URL! Domain name cannot contain spaces.",
            )
        host = parsed.netloc.split("@")[-1].split(":")[0]
        if not host or ("." not in host and host.lower() != "localhost"):
            return (
                False,
                "invalid",
                "Invalid URL! Please include a valid domain name (e.g., https://example.com).",
            )
        return True, "url", "Valid URL detected!"

    return True, "text", "Valid text input ready!"


def normalize_format(file_format: str) -> str:
    """Normalize and validate the requested image format."""
    if not isinstance(file_format, str):
        raise ValueError("Image format must be a string.")

    fmt = file_format.strip().lower()
    if fmt == "jpeg":
        fmt = "jpg"

    if fmt not in SUPPORTED_FORMATS:
        raise ValueError(
            f"Unsupported image format '{file_format}'. Supported formats: {', '.join(SUPPORTED_FORMATS)}."
        )
    return fmt


def validate_color(color: str, default: str = "#000000") -> str:
    """Validate a color name or hex code using Pillow's ImageColor."""
    if color is None or not str(color).strip():
        return default

    cleaned = str(color).strip()
    try:
        ImageColor.getrgb(cleaned)
    except ValueError as exc:
        raise ValueError(
            f"Invalid color '{cleaned}'. Provide a valid hex code (e.g., #000000) or color name."
        ) from exc
    return cleaned


def sanitize_filename(filename: str, file_format: str = "png") -> str:
    """Sanitize a user-provided filename and ensure the proper extension."""
    fmt = normalize_format(file_format)

    if not isinstance(filename, str) or not filename.strip():
        raise ValueError("Filename cannot be empty.")

    base = Path(filename.strip()).name
    if base.lower().endswith((".png", ".jpg", ".jpeg")):
        base = Path(base).stem

    sanitized = _INVALID_FILENAME_CHARS.sub("_", base).strip(". ")
    if not sanitized:
        raise ValueError("Filename contains no valid characters.")

    return f"{sanitized}.{fmt}"


def generate_qr_code(
    data: str,
    filename: str = "my_qr_code",
    file_format: str = "png",
    fill_color: str = "#000000",
    back_color: str = "#FFFFFF",
    box_size: int = 10,
    border: int = 4,
    error_correction: str = "M",
    output_dir: Path | str = DEFAULT_OUTPUT_DIR,
    save_to_disk: bool = True,
) -> dict[str, Any]:
    """Generate a customized QR code image, optionally save it, and return metadata + bytes."""
    is_valid, input_type, validation_msg = validate_qr_input(data)
    if not is_valid:
        raise ValueError(validation_msg)

    cleaned_data = data.strip()
    fmt = normalize_format(file_format)
    final_filename = sanitize_filename(filename, fmt)
    validated_fill = validate_color(fill_color, default="#000000")
    validated_back = validate_color(back_color, default="#FFFFFF")

    if not isinstance(box_size, int) or isinstance(box_size, bool):
        raise ValueError("QR box size must be an integer.")
    if not (MIN_BOX_SIZE <= box_size <= MAX_BOX_SIZE):
        raise ValueError(f"QR box size must be between {MIN_BOX_SIZE} and {MAX_BOX_SIZE}.")

    if not isinstance(border, int) or isinstance(border, bool):
        raise ValueError("Border size must be an integer.")
    if not (MIN_BORDER <= border <= MAX_BORDER):
        raise ValueError(f"Border size must be between {MIN_BORDER} and {MAX_BORDER}.")

    ec_key = str(error_correction).strip().upper()
    if ec_key not in ERROR_CORRECTION_LEVELS:
        raise ValueError(
            f"Unsupported error correction level '{error_correction}'. Choose from: {', '.join(ERROR_CORRECTION_LEVELS)}."
        )

    qr = qrcode.QRCode(
        version=None,
        error_correction=ERROR_CORRECTION_LEVELS[ec_key],
        box_size=box_size,
        border=border,
    )

    try:
        qr.add_data(cleaned_data, optimize=0)
        qr.make(fit=True)
    except DataOverflowError as exc:
        raise ValueError("Input data exceeds maximum QR code capacity.") from exc

    img = qr.make_image(
        fill_color=validated_fill,
        back_color=validated_back,
    ).convert("RGB")

    pil_format = "JPEG" if fmt == "jpg" else "PNG"
    buffer = io.BytesIO()
    img.save(buffer, format=pil_format)
    image_bytes = buffer.getvalue()

    saved_path: Path | None = None
    if save_to_disk:
        target_dir = Path(output_dir)
        target_dir.mkdir(parents=True, exist_ok=True)
        saved_path = target_dir / final_filename
        saved_path.write_bytes(image_bytes)

    return {
        "image_bytes": image_bytes,
        "filename": final_filename,
        "filepath": str(saved_path) if saved_path is not None else None,
        "format": fmt.upper(),
        "mime_type": MIME_TYPES[fmt],
        "width": img.width,
        "height": img.height,
        "box_size": box_size,
        "border": border,
        "error_correction": ec_key,
        "fill_color": validated_fill,
        "back_color": validated_back,
        "input_type": input_type,
        "data": cleaned_data,
    }


def run_cli() -> None:
    """Run the interactive command-line QR Code Generator."""
    raw_input = input("Enter URL or text: ").strip()
    is_valid, _, msg = validate_qr_input(raw_input)
    if not is_valid:
        print(msg)
        raise SystemExit(1)

    filename = input("Enter filename: ").strip()
    if not filename:
        print("Filename cannot be empty!")
        raise SystemExit(1)

    raw_format = input("Select format (png/jpg): ").strip().lower()
    if raw_format not in SUPPORTED_FORMATS:
        print("Invalid format! Using PNG.")
        raw_format = "png"

    fill_color = input("Enter QR color (default: black): ").strip() or "black"
    back_color = input("Enter background color (default: white): ").strip() or "white"

    raw_size = input("Enter QR code size (default: 10): ").strip()
    size = int(raw_size) if raw_size.isdigit() and int(raw_size) >= 1 else 10

    try:
        result = generate_qr_code(
            data=raw_input,
            filename=filename,
            file_format=raw_format,
            fill_color=fill_color,
            back_color=back_color,
            box_size=size,
        )
    except (ValueError, OSError) as exc:
        print(f"Error generating QR code: {exc}")
        raise SystemExit(1) from exc

    print("\nSuccessfully Done!")
    print(f"QR Code saved at: {result['filepath']}")


if __name__ == "__main__":
    run_cli()
