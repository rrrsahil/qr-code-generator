# QR Code Generator

import qrcode
import os
from urllib.parse import urlparse

url = input("Enter URL: ").strip()
parsed_url = urlparse(url)

if parsed_url.scheme not in ["http", "https"] or not parsed_url.netloc:
    print("Invalid URL! Please enter a valid HTTP/HTTPS URL.")
    exit()

filename = input("Enter filename: ").strip()

if not filename:
    print("Filename cannot be empty!")
    exit()

#Select image format
file_format = input("Select format (png/jpg): ").strip().lower()

if file_format not in ["png", "jpg"]:
    print("Invalid format! Using PNG.")
    file_format = "png"

if filename.lower().endswith((".png", ".jpg", ".jpeg")):
    filename = os.path.splitext(filename)[0]

filename += "." + file_format

fill_color = input("Enter QR color (default: black): ").strip()
back_color = input("Enter background color (default: white): ").strip()

if not fill_color:
    fill_color = "black"

if not back_color:
    back_color = "white"

size = input("Enter QR code size (default: 10): ").strip()

if not size.isdigit() or int(size) < 1:
    size = 10
else:
    size = int(size)

qr = qrcode.QRCode(
    version=None,
    box_size=size,
    border=4
)

qr.add_data(url)
qr.make(fit=True)

img = qr.make_image(
    fill_color=fill_color,
    back_color=back_color
).convert("RGB")

os.makedirs("output", exist_ok=True)

filepath = os.path.join("output", filename)

if file_format == "jpg":
    img.save(filepath, format="JPEG")
else:
    img.save(filepath, format="PNG")

print(f"\nSuccessfully Done!")
print(f"QR Code saved at: {filepath}")
