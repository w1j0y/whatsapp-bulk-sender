"""
WhatsApp Bulk Message Sender with Emoji Support
================================================
Reads contacts and messages from a CSV or Excel file and sends them
via WhatsApp Web. Supports emojis, phone numbers, and group chats.

SPREADSHEET FORMAT:
    Column K (index 10) = Message text (with emojis)
    Column L (index 11) = Phone number (with country code)
    Column M (index 12) = Group name (optional — if filled, sends to group instead)

SETUP:
    pip install selenium webdriver-manager pandas openpyxl

USAGE:
    python whatsapp_bulk_sender.py

    Then follow the prompts to select your file and send messages.
"""

import time
import sys
import os
import random

try:
    import pandas as pd
    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.common.by import By
    from selenium.webdriver.common.keys import Keys
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from webdriver_manager.chrome import ChromeDriverManager
except ImportError as e:
    print(f"\n❌ Missing package: {e}")
    print("   Run this command first:")
    print("   pip install selenium webdriver-manager pandas openpyxl")
    sys.exit(1)


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
CHROME_PROFILE_DIR = os.path.join(os.path.expanduser("~"), "whatsapp_chrome_profile")

# Column positions (0-indexed) — K=10, L=11, M=12
COL_MESSAGE = 10   # Column K
COL_PHONE = 11     # Column L
COL_GROUP = 12     # Column M

# Delay between messages (seconds) — randomized to seem more natural
MIN_DELAY = 8
MAX_DELAY = 15


# ---------------------------------------------------------------------------
# Browser Setup
# ---------------------------------------------------------------------------
def create_driver():
    """Create a Chrome browser instance with a persistent profile."""
    options = Options()
    options.add_argument(f"--user-data-dir={CHROME_PROFILE_DIR}")
    options.add_argument("--start-maximized")
    options.add_experimental_option("excludeSwitches", ["enable-logging"])

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    return driver


def wait_for_whatsapp_load(driver):
    """Wait until WhatsApp Web is fully loaded."""
    print("\n⏳ Opening WhatsApp Web...")
    driver.get("https://web.whatsapp.com")

    print("📱 Waiting for WhatsApp to load (scan QR code if prompted)...")
    WebDriverWait(driver, 120).until(
        EC.presence_of_element_located(
            (By.XPATH, '//div[@contenteditable="true" and @data-tab="3"]')
        )
    )
    print("✅ WhatsApp Web is ready!\n")
    time.sleep(2)


# ---------------------------------------------------------------------------
# Chat Opening
# ---------------------------------------------------------------------------
def open_chat_by_phone(driver, phone_number):
    """Open a chat with a specific phone number."""
    clean_number = str(phone_number).replace(" ", "").replace("-", "").replace("+", "")
    url = f"https://web.whatsapp.com/send?phone={clean_number}"
    driver.get(url)

    try:
        WebDriverWait(driver, 30).until(
            EC.presence_of_element_located(
                (By.XPATH, '//div[@contenteditable="true" and @data-tab="10"]')
            )
        )
        time.sleep(1)
        return True
    except Exception:
        # Check if "Phone number shared via url is invalid" popup appeared
        try:
            driver.find_element(By.XPATH, '//*[contains(text(), "invalid")]')
            print(f"   ❌ Invalid phone number: {clean_number}")
        except Exception:
            print(f"   ❌ Could not open chat with: {clean_number}")
        return False


def open_chat_by_group(driver, group_name):
    """Search for and open a group chat by name."""
    # Go back to main screen first
    driver.get("https://web.whatsapp.com")
    time.sleep(3)

    # Click the search box
    search_box = WebDriverWait(driver, 15).until(
        EC.presence_of_element_located(
            (By.XPATH, '//div[@contenteditable="true" and @data-tab="3"]')
        )
    )
    search_box.click()
    time.sleep(0.5)

    # Clear any existing text and type group name
    search_box.send_keys(Keys.CONTROL, "a")
    search_box.send_keys(Keys.DELETE)
    time.sleep(0.3)
    search_box.send_keys(group_name)
    time.sleep(2)

    try:
        chat_result = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located(
                (By.XPATH, f'//span[@title="{group_name}"]')
            )
        )
        chat_result.click()
        time.sleep(1)

        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located(
                (By.XPATH, '//div[@contenteditable="true" and @data-tab="10"]')
            )
        )
        return True
    except Exception:
        print(f'   ❌ Could not find group: "{group_name}"')
        return False


# ---------------------------------------------------------------------------
# Message Sending
# ---------------------------------------------------------------------------
def send_message(driver, message):
    """Type and send a message in the currently open chat."""
    input_box = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located(
            (By.XPATH, '//div[@contenteditable="true" and @data-tab="10"]')
        )
    )
    input_box.click()
    time.sleep(0.5)

    # Handle multi-line messages
    lines = message.split("\n")
    for i, line in enumerate(lines):
        # Use JavaScript insertText to preserve emojis
        driver.execute_script(
            """
            var element = arguments[0];
            element.focus();
            document.execCommand('insertText', false, arguments[1]);
            """,
            input_box,
            line,
        )
        if i < len(lines) - 1:
            input_box.send_keys(Keys.SHIFT, Keys.ENTER)
            time.sleep(0.1)

    time.sleep(0.5)
    input_box.send_keys(Keys.ENTER)
    return True


# ---------------------------------------------------------------------------
# File Reading
# ---------------------------------------------------------------------------
def load_spreadsheet(filepath):
    """Load a CSV or Excel file and return the data."""
    ext = os.path.splitext(filepath)[1].lower()

    if ext == ".csv":
        df = pd.read_csv(filepath, header=0)
    elif ext in [".xlsx", ".xls"]:
        df = pd.read_excel(filepath, header=0)
    else:
        print(f"❌ Unsupported file format: {ext}")
        print("   Please use .csv, .xlsx, or .xls")
        return None

    return df


def extract_contacts(df):
    """Extract message, phone, and group from the dataframe."""
    contacts = []
    total_cols = df.shape[1]

    for idx, row in df.iterrows():
        # Get message from column K (index 10)
        message = str(row.iloc[COL_MESSAGE]).strip() if total_cols > COL_MESSAGE else ""
        # Get phone from column L (index 11)
        phone = str(row.iloc[COL_PHONE]).strip() if total_cols > COL_PHONE else ""
        # Remove trailing .0 that pandas adds when reading numbers as floats
        if phone.endswith(".0"):
            phone = phone[:-2]
        # Get group from column M (index 12) — optional
        group = ""
        if total_cols > COL_GROUP:
            group = str(row.iloc[COL_GROUP]).strip()
            if group.lower() == "nan":
                group = ""

        # Clean up NaN values
        if message.lower() == "nan":
            message = ""
        if phone.lower() == "nan":
            phone = ""

        # Skip rows with no message
        if not message:
            continue

        # Must have either phone or group
        if not phone and not group:
            continue

        contacts.append({
            "row": idx + 2,  # +2 for 1-indexed + header row
            "message": message,
            "phone": phone,
            "group": group,
        })

    return contacts


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    print("=" * 55)
    print("  WhatsApp Bulk Sender (with Emoji Support! 🎉)")
    print("=" * 55)
    print()
    print("  Spreadsheet format:")
    print("    Column K = Message")
    print("    Column L = Phone number (with country code)")
    print("    Column M = Group name (optional)")
    print()
    print("  If Column M has a group name, it sends to the group.")
    print("  Otherwise, it sends to the phone number in Column L.")
    print()

    # Get file path
    filepath = input("📁 Enter path to your CSV or Excel file: ").strip()
    filepath = filepath.strip('"').strip("'")  # Remove quotes if dragged in

    if not os.path.exists(filepath):
        print(f"❌ File not found: {filepath}")
        sys.exit(1)

    # Load data
    print("\n📊 Loading spreadsheet...")
    df = load_spreadsheet(filepath)
    if df is None:
        sys.exit(1)

    contacts = extract_contacts(df)

    if not contacts:
        print("❌ No valid contacts found. Check that columns K, L, M have data.")
        sys.exit(1)

    # Preview
    print(f"\n📋 Found {len(contacts)} messages to send:\n")
    print(f"{'Row':<6} {'Target':<30} {'Message Preview':<40}")
    print("-" * 76)
    for c in contacts:
        target = c["group"] if c["group"] else f"+{c['phone']}"
        preview = c["message"][:37] + "..." if len(c["message"]) > 37 else c["message"]
        # Replace newlines in preview
        preview = preview.replace("\n", " ")
        print(f"{c['row']:<6} {target:<30} {preview:<40}")

    print()
    confirm = input("🚀 Ready to send? (yes/no): ").strip().lower()
    if confirm not in ["yes", "y"]:
        print("Cancelled.")
        sys.exit(0)

    # Start browser
    driver = create_driver()

    try:
        wait_for_whatsapp_load(driver)

        sent = 0
        failed = 0

        for i, contact in enumerate(contacts):
            row_num = contact["row"]
            target = contact["group"] if contact["group"] else contact["phone"]
            target_type = "group" if contact["group"] else "phone"

            print(f"\n[{i+1}/{len(contacts)}] Row {row_num}: Sending to {target_type} → {target}")

            # Open the chat
            if target_type == "group":
                success = open_chat_by_group(driver, contact["group"])
            else:
                success = open_chat_by_phone(driver, contact["phone"])

            if success:
                if send_message(driver, contact["message"]):
                    print(f"   ✅ Sent!")
                    sent += 1
                else:
                    print(f"   ❌ Failed to send message")
                    failed += 1
            else:
                failed += 1

            # Random delay between messages to avoid being flagged
            if i < len(contacts) - 1:
                delay = random.uniform(MIN_DELAY, MAX_DELAY)
                print(f"   ⏳ Waiting {delay:.0f} seconds before next message...")
                time.sleep(delay)

        # Summary
        print("\n" + "=" * 40)
        print(f"  ✅ Sent: {sent}")
        print(f"  ❌ Failed: {failed}")
        print(f"  📊 Total: {len(contacts)}")
        print("=" * 40)

    except KeyboardInterrupt:
        print("\n\n⚠️ Interrupted by user.")
    finally:
        input("\nPress Enter to close the browser...")
        driver.quit()


if __name__ == "__main__":
    main()
