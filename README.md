# 📱 WhatsApp Bulk Sender

Send personalized WhatsApp messages from a spreadsheet — with full emoji support 🐾🥰

![Python](https://img.shields.io/badge/Python-3.8+-blue?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey)

## The Problem

If you've ever tried sending WhatsApp messages from a spreadsheet using `wa.me` links or the WhatsApp URL API, you've hit these walls:

- **Emojis break** — They show up as `��` or get stripped entirely
- **No group support** — `wa.me` links only work with phone numbers, not groups
- **Manual one-by-one** — No native way to bulk send from a sheet

This tool solves all three.

## How It Works

1. Prepare your contacts and messages in a spreadsheet (Excel or CSV)
2. Export/download the file
3. Run the script — it opens WhatsApp Web and sends each message automatically
4. Messages are typed directly into the chat input, so **emojis, multi-line text, and special characters all work perfectly**

## Spreadsheet Format

The script reads three specific columns from your spreadsheet:

| Column K | Column L | Column M |
|----------|----------|----------|
| **Message** | **Phone Number** | **Group Name** |
| Your message text (emojis included ✅) | Country code + number (e.g. `19545551234`) | Exact group name (optional) |

**Routing logic:**
- If **Column M** (Group Name) has a value → sends to that group
- If **Column M** is empty → sends to the phone number in **Column L**

Columns A–J can contain anything you want (client info, notes, tags, etc.) — the script only reads K, L, and M.

> A sample spreadsheet is included in the `sample/` folder to get you started.

## Quick Start

### Prerequisites
- **Python 3.8+** — [Download here](https://www.python.org/downloads/) (check "Add Python to PATH" during install)
- **Google Chrome** — [Download here](https://www.google.com/chrome/)

### Installation

**Windows:**
```bash
py -m pip install -r requirements.txt
```

**Linux / macOS:**
```bash
pip install -r requirements.txt
```

Or install packages individually:
```bash
pip install selenium webdriver-manager pandas openpyxl
```

### Usage

```bash
python whatsapp_bulk_sender.py
```

1. Enter the path to your CSV or Excel file (tip: drag the file into the terminal to paste the path)
2. Review the preview table of all messages and targets
3. Type `yes` to confirm
4. On first run, scan the QR code with your phone (WhatsApp → Linked Devices → Link a Device)
5. Messages are sent automatically with random delays between each one

```
=======================================================
  WhatsApp Bulk Sender (with Emoji Support! 🎉)
=======================================================

📁 Enter path to your CSV or Excel file: contacts.csv

📊 Loading spreadsheet...

📋 Found 3 messages to send:

Row    Target                         Message Preview
----------------------------------------------------------------------------
2      +19545551234                   Hi Billy and Samantha,  Hope you'r...
3      Paws & Play Daycare            Hi everyone! 🎉  Just a reminder...
4      +15125559876                   Hi Sarah,  Leo's grooming appointm...

🚀 Ready to send? (yes/no): yes
```

## Phone Number Format

Use the full international format **without** `+`, spaces, or dashes:

| ❌ Won't work | ✅ Correct |
|---|---|
| +1 (954) 555-1234 | 19545551234 |
| 961-71-123-456 | 96171123456 |
| 071 123 456 | 96171123456 |

> **Google Sheets tip:** Format the phone column as **Plain Text** (Format → Number → Plain Text) before entering numbers to prevent them from being converted to scientific notation.

## Configuration

You can adjust the delay between messages at the top of `whatsapp_bulk_sender.py`:

```python
MIN_DELAY = 8    # Minimum seconds between messages
MAX_DELAY = 15   # Maximum seconds between messages
```

Increase these values if you're sending to a large list to reduce the risk of your account being temporarily restricted.

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `pip` not found | Use `py -m pip install` (Windows) or `python3 -m pip install` (Linux/Mac) |
| File not found | Drag the file into the terminal instead of typing the path |
| QR code not showing | Delete the `whatsapp_chrome_profile` folder in your home directory and try again |
| Group not found | The group name must match **exactly** as it appears in WhatsApp (case-sensitive) |
| Phone number shows `.0` | Already handled in the script — pandas float conversion is stripped automatically |
| Chrome version mismatch | `webdriver-manager` handles this automatically, but try `pip install --upgrade webdriver-manager` |
| Messages not sending | WhatsApp Web may have updated its UI — open an issue |

## ⚠️ Important Disclaimers

- **WhatsApp Terms of Service:** Automating WhatsApp Web is against WhatsApp's ToS. Use this tool at your own risk. Your account may be temporarily or permanently restricted if WhatsApp detects automated behavior.
- **Not for spam:** This tool is intended for legitimate business communication — appointment reminders, follow-ups, and client outreach. Do not use it for unsolicited bulk messaging.
- **Start small:** Test with 2–3 contacts before sending to a large list.
- **Rate limits:** WhatsApp may flag accounts that send too many messages too quickly. The built-in random delays help, but increase them for larger batches.

## Project Structure

```
whatsapp-bulk-sender/
├── whatsapp_bulk_sender.py   # Main script
├── requirements.txt          # Python dependencies
├── sample/
│   └── sample_contacts.xlsx  # Sample spreadsheet template
├── LICENSE                   # MIT License
├── .gitignore
└── README.md
```

## Contributing

Contributions are welcome! Some ideas:

- [ ] Add support for sending images/attachments
- [ ] Add a `--dry-run` flag to preview without sending
- [ ] Support custom column mapping via command-line arguments
- [ ] Add CSV export of send results (sent/failed per row)
- [ ] GUI wrapper for non-technical users

## License

MIT — see [LICENSE](LICENSE) for details.

---

Built by [Rycron](https://rycron.com) — AI automation for small and medium businesses.
