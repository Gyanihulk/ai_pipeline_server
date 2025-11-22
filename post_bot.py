import json
import random
import time
from playwright.sync_api import sync_playwright
import os

COOKIES_FILE = "cookies.json"
import pyautogui
import time

def close_finder_cancel():
    """
    Detect and click the macOS Finder 'Cancel' button using PyAutoGUI.
    """
    print("🔍 Looking for macOS Finder Cancel button...")

    # Allow Finder popup to render
    time.sleep(1.5)

    try:
        # Try to locate Cancel button on screen (provide multiple images if needed)
        cancel_btn = pyautogui.locateCenterOnScreen("cancel_btn.png", confidence=0.8)

        if cancel_btn:
            print(f"🖱 Clicking Cancel button at {cancel_btn}...")
            pyautogui.moveTo(cancel_btn.x, cancel_btn.y, duration=0.2)
            pyautogui.click()
            print("✅ Finder Cancel clicked!")
            return True
        
        print("⚠️ Cancel button not found — try adjusting the screenshot.")
        return False

    except Exception as e:
        print("❌ PyAutoGUI error:", e)
        return False
    
    
def human_wait(min_seconds=3, max_seconds=4):
    """Human-like random delay."""
    sleep_time = random.uniform(min_seconds, max_seconds)
    print(f"⏳ Waiting {sleep_time:.2f} seconds...")
    time.sleep(sleep_time)


def load_cookies(context):
    """Load and sanitize cookies so Playwright accepts them."""
    with open(COOKIES_FILE, "r") as f:
        cookies = json.load(f)

    cleaned = []
    for c in cookies:

        raw_same = str(c.get("sameSite", "")).lower().strip()

        if raw_same in ["no_restriction", "unspecified", "unspecified_by_browser", "", "none", "null"]:
            c["sameSite"] = "None"
        elif raw_same == "lax":
            c["sameSite"] = "Lax"
        elif raw_same == "strict":
            c["sameSite"] = "Strict"
        else:
            c["sameSite"] = "None"

        # Force valid booleans
        c["secure"] = bool(c.get("secure", False))
        c["httpOnly"] = bool(c.get("httpOnly", False))

        # Remove Playwright-unsupported fields
        for bad in ["storeId", "hostOnly", "session", "firstPartyDomain"]:
            c.pop(bad, None)

        cleaned.append(c)

    print("🔍 Cleaned cookies:", cleaned[:2], "...")
    context.add_cookies(cleaned)
    print("✅ Cookies loaded successfully!")


def run_bot():
    with sync_playwright() as p:

        # ===================================================
        # Launch browser with DevTools and human-like settings
        # ===================================================
        browser = p.chromium.launch(
            headless=False,
            devtools=True,   # 👈 OPEN DEVELOPER TOOLS AUTOMATICALLY
            args=[
                "--disable-blink-features=AutomationControlled",
                "--disable-web-security",
                "--disable-features=IsolateOrigins,site-per-process",
                "--start-maximized"
            ]
        )

        context = browser.new_context(
            viewport={"width": 1600, "height": 900},
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"
        )

        load_cookies(context)

        page = context.new_page()

        print("🌍 Navigating to LinkedIn feed...")
        page.goto("https://www.linkedin.com/feed/", wait_until="load")

        # 👇 Human-like wait
        human_wait()

        # Validate login
        if "feed" in page.url:
            print("🎉 Logged in via cookies!")
        else:
            print("❌ Login failed — cookies may be expired.")
            return


        human_wait()


       # -------------------------------------------------------
        # CLICK THE "Photo" BUTTON (Human-like behavior)
        # -------------------------------------------------------
        print("📸 Clicking the Photo upload button...")

        photo_button_selectors = [
            "button.image-detour-btn",
            "button[aria-label='Add a photo']",
            "//button[contains(., 'Photo')]",
        ]

        clicked = False
        for selector in photo_button_selectors:
            try:
                page.click(selector, timeout=5000)
                clicked = True
                print(f"✅ Photo button clicked via: {selector}")
                break
            except:
                pass

        if not clicked:
            print("❌ Could NOT click the Photo button — UI changed?")
        else:
            human_wait()   # <-- use your function here


        # -------------------------------------------------------
        # UPLOAD IMAGES (bypassing Finder automatically)
        # -------------------------------------------------------
        IMAGES_FOLDER = "data/diagrams/1"

        images = [
            os.path.join(IMAGES_FOLDER, f)
            for f in os.listdir(IMAGES_FOLDER)
            if f.lower().endswith(".png")
        ]

        print("🖼 Images found:", images)

        try:
            file_input = page.wait_for_selector("input[type='file']", timeout=8000)
            file_input.set_input_files(images)
            print("✅ Images successfully uploaded!")
        except Exception as e:
            print("❌ Error uploading images:", e)


        # -------------------------------------------------------
        # WAIT FOR LINKEDIN TO PROCESS IMAGE PREVIEWS
        # -------------------------------------------------------
        print("⏳ Waiting for LinkedIn to generate previews...")

        try:
            page.wait_for_selector("div.share-box-media-upload__media-item", timeout=15000)
            print("✅ Previews detected — images processed!")
        except:
            print("⚠️ Could not detect preview container — continuing anyway.")

        human_wait(2, 3)  # Slightly shorter wait here
        close_finder_cancel()

        # -------------------------------------------------------
        # CLICK THE "Next" BUTTON
        # -------------------------------------------------------
        next_button_selectors = [
            "button.share-box-footer__primary-btn",
            "button[aria-label='Next']",
            "//button[contains(., 'Next')]"
        ]

        clicked_next = False
        for selector in next_button_selectors:
            try:
                page.click(selector, timeout=5000)
                clicked_next = True
                print(f"➡️ Clicked Next button using: {selector}")
                break
            except:
                pass

        if not clicked_next:
            print("❌ Could NOT click the Next button.")
        else:
            human_wait()
            print("🎉 Ready for caption entry & posting!")
            
            
        POST_FILE = "data/linkedin_posts/1.txt"
        with open(POST_FILE, "r") as f:
            caption_text = f.read().strip()

        print("📝 Inserting caption...")
        editor = page.wait_for_selector("div.ql-editor", timeout=6000)
        editor.fill("")  # clear initial
        editor.type(caption_text, delay=10)

        print("✅ Caption added successfully!")
        human_wait(2,6)
        # -------------------------------------------------------
        # CLICK THE "POST" BUTTON
        # -------------------------------------------------------
        print("🚀 Attempting to click the POST button...")

        post_selectors = [
            "button.share-actions__primary-action",    # most stable
            "button:has-text('Post')",                 # Playwright text selector
            "//button[contains(., 'Post')]"            # XPath fallback
        ]

        clicked_post = False
        for selector in post_selectors:
            try:
                page.click(selector, timeout=6000)
                clicked_post = True
                print(f"🎉 POST button clicked using selector: {selector}")
                break
            except:
                pass

        if not clicked_post:
            print("❌ Could NOT click Post button. Trying JS force-click...")
            try:
                page.evaluate("""
                    const btn = document.querySelector('button.share-actions__primary-action');
                    if (btn) btn.click();
                """)
                print("⚡ JS forced click executed.")
            except:
                print("🚨 JS click failed too — UI selectors may have changed.")

        # Final wait to mimic human posting action
        human_wait()

        page.pause()


if __name__ == "__main__":
    run_bot()
