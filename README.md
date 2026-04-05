# 📱 Phone Number Generator

A lightweight desktop application that generates bulk phone number lists in any format you define — built with Python and a clean native GUI.

> **Built with pride using [Claude AI](https://claude.ai) by Anthropic.** Every line of this tool — from the generator logic to the interface — was crafted in collaboration with Claude. Full credit and gratitude to Anthropic for making this possible. 🤖✨

---

## ✨ Features

- **Custom format builder** — define as many output formats as you need, each with its own fixed prefix, separator, and filename
- **Flexible separators** — choose space, dash, dot, or no separator between prefix and digits
- **Configurable digit length** — generate 1 to 12 random digits (up to 1 trillion combinations)
- **Live preview** — see exactly what each output line will look like before generating
- **Real-time stats** — total combinations, estimated file size, and lines per file update as you type
- **Output folder picker** — choose where files are saved with a Browse button
- **Background generation** — the UI stays fully responsive while files are being written
- **Progress tracking** — live progress bar with speed (M lines/sec) and ETA
- **Completion summary** — shows final file sizes and time taken when done
- **Zero dependencies** — runs on plain Python with no extra packages

---

## 🖥️ Screenshots

> The app running with two output formats configured, showing a live preview and progress bar.

<img width="791" height="921" alt="image" src="https://github.com/user-attachments/assets/e08b81e2-918f-44d9-83e4-148cc5cc4ece" />


---

## 🚀 Getting Started

### Requirements

- Python **3.6 or newer**
- No additional packages — uses only Python's built-in `tkinter` library

### Run the app

```bash
python PhoneNumberGenerator.py
```

Or on some systems:

```bash
python3 PhoneNumberGenerator.py
```

That's it. No `pip install`, no virtual environments, no setup.

---

## 🗂️ How to Use

### 1. Configure your output formats

Each format produces one output file. For every format you can set:

| Field | Description | Example |
|---|---|---|
| **Fixed prefix** | The part that stays the same on every line | `0300`, `+92 300`, `+1 415` |
| **Separator** | Character between prefix and random digits | Space, `-`, `.`, or none |
| **Output filename** | Name (or full path) of the output file | `pakistan_0300.txt` |

Click **+ Add format** to add more output files. Click **✕ remove** to delete one.

### 2. Set the number of random digits

Use the spinner to set how many digits are appended after the prefix. The default is **7 digits**, which gives 10,000,000 combinations (0000000 → 9999999).

| Digits | Combinations |
|---|---|
| 4 | 10,000 |
| 7 | 10,000,000 |
| 10 | 10,000,000,000 |

### 3. Choose an output folder

Type a path or click **Browse** to pick a folder. If a filename in a format already contains a full path, that path is used directly.

### 4. Click Generate Files

The app will:
1. Start writing all files simultaneously
2. Show a live progress bar with percentage, speed, and ETA
3. Display a completion summary with file sizes when done

---

## 📁 Example Output

With default settings (prefix `0300`, separator space, 7 digits):

```
0300 0000000
0300 0000001
0300 0000002
...
0300 9999999
```

With prefix `+92 300`, separator space, 7 digits:

```
+92 300 0000000
+92 300 0000001
...
+92 300 9999999
```

---

## ⚡ Performance

The generator uses buffered I/O and processes numbers in chunks of 100,000 at a time, keeping the UI responsive throughout. Typical speeds on modern hardware:

| File size | Approx. time |
|---|---|
| 10M lines (~95 MB) | 15–30 seconds |
| 50M lines (~475 MB) | 1–3 minutes |
| 100M lines (~950 MB) | 3–6 minutes |

*Actual speed depends on your disk write speed and CPU.*

---

## 🔧 Project Structure

```
PhoneNumberGenerator/
├── PhoneNumberGenerator.py   # Main application (single file, no dependencies)
├── README.md                 # This file
└── generate_numbers.py       # Original script (the starting point)
```

---

## 💡 Use Cases

- Generating test datasets for telecom applications
- Building lookup tables for number validation
- Populating databases for development and QA
- Research and analysis on number range coverage

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome! Feel free to open an issue or submit a pull request.

---

## 🙏 Credits & Acknowledgements

This tool was **designed and built in full collaboration with [Claude AI](https://claude.ai)**, the AI assistant made by [Anthropic](https://www.anthropic.com).

The journey went like this:
1. Started with a simple Python script to generate number combinations
2. Asked Claude to turn it into a browser-based UI
3. Then asked Claude to package it as a proper desktop application with a native GUI

Claude wrote the entire codebase — the generator logic, the threading model, the tkinter interface, the progress tracking, and this README. This project is a great example of what's possible when human ideas meet AI capability.

> *"I want to mention proudly that I built this tool with Claude AI."*
> — The developer behind this project

If you find this useful, consider checking out [Claude by Anthropic](https://claude.ai) — it's genuinely remarkable what you can build together.

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

---

<p align="center">
  Made with ❤️ and <a href="https://claude.ai">Claude AI by Anthropic</a>
</p>
