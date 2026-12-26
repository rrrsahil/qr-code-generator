# 🔳 QR Code Generator

A simple and customizable **QR Code Generator** built using Python and Streamlit. It converts valid URLs or text into QR codes with support for PNG and JPG image formats, custom foreground and background colors, adjustable QR code sizes, border modules, and error correction levels.

## 📑 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Technologies Used](#-technologies-used)
- [Project Structure](#-project-structure)
- [Installation and Setup](#-installation-and-setup)
- [How to Use](#-how-to-use)
- [Output](#-output)
- [Future Improvements](#-future-improvements)
- [License](#-license)
- [Author](#-author)

## 📌 Overview

The QR Code Generator is a Python and Streamlit web application (with CLI support) that allows users to generate QR codes from HTTP/HTTPS URLs or plain text.

Users can customize the generated QR code by choosing the output filename, image format, QR foreground color, background color, QR code size, border size, and error correction level.

Generated QR code images can be previewed and downloaded directly from the web interface, and are also saved inside the `output` directory.

## ✨ Features

- 🔗 **URL Validation:** Accepts valid HTTP and HTTPS URLs.
- 🎨 **Custom QR Colors:** Choose custom foreground and background colors.
- 🖼️ **Multiple Image Formats:** Save QR codes in PNG or JPG format.
- 📏 **Adjustable QR Size:** Customize the QR code size using the box size option.
- 📝 **Custom Filename:** Choose a filename for the generated QR code.
- 🛡️ **Input Validation:** Handles invalid URLs, empty filenames, and invalid format selections.
- 📁 **Automatic Output Directory:** Creates the `output` folder automatically if it does not exist.
- ⚡ **Simple CLI Interface:** Generate QR codes directly from the terminal.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python 3 | Core application logic |
| Streamlit | Web application UI |
| qrcode | QR code generation |
| Pillow | Image processing and saving |
| pathlib | File and directory management |
| urllib.parse | URL validation |

## 📂 Project Structure

```text
QR-Code-Generator/
│
├── output/
│   └── rrrsahil.png
│
├── app.py
├── main.py
├── requirements.txt
├── README.md
├── LICENSE
└── .gitignore
```

## 🚀 Installation and Setup

### Prerequisites

- Python 3.x installed on your system.
- Git installed (optional, for cloning the repository).

### 1. Clone the Repository

```bash
git clone https://github.com/rrrsahil/qr-code-generator.git
```

### 2. Navigate to the Project Directory

```bash
cd qr-code-generator
```

### 3. Create a Virtual Environment

```bash
python -m venv env
```

### 4. Activate the Virtual Environment

**Windows PowerShell:**

```powershell
.\env\Scripts\Activate.ps1
```

**Windows Command Prompt:**

```cmd
env\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the Application

**Streamlit Web App:**

```bash
streamlit run app.py
```

**CLI Mode:**

```bash
python main.py
```

## 🕹️ How to Use

After running the application, follow the terminal prompts:

1. Enter a valid HTTP or HTTPS URL.
2. Enter your preferred output filename.
3. Select the image format (`png` or `jpg`).
4. Enter the QR code foreground color (default: black).
5. Enter the background color (default: white).
6. Enter the QR code size (default: 10).
7. The generated QR code will be saved inside the `output` directory.

### Example

```text
Enter URL: https://github.com/rrrsahil
Enter filename: github-qr
Select format (png/jpg): png
Enter QR color (default: black): black
Enter background color (default: white): white
Enter QR code size (default: 10): 11

Successfully Done!
QR Code saved at: output/github-qr.png
```

## 📸 Output

Generated QR codes are saved in the `output` folder.

![QR Code Generator Output](output/rrrsahil.png)

## 🔮 Future Improvements

- Add a responsive Streamlit web interface.
- Generate QR codes from text, email addresses, phone numbers, and Wi-Fi credentials.
- Add logo and image embedding support.
- Add QR code preview before downloading.
- Support batch QR code generation.
- Add downloadable QR code options in the web interface.

## 📄 License

This project is licensed under the [MIT License](LICENSE).

## 👨‍💻 Author

**Alok Pandit**

GitHub: [@rrrsahil](https://github.com/rrrsahil)

---

If you find this project useful, consider giving it a ⭐ on GitHub!