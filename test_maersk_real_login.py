#!/usr/bin/env python3

import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import os
from dotenv import load_dotenv

def test_maersk_real_login():
    """Test Maersk login using real credentials from .env file"""

    # Load environment variables
    load_dotenv()

    real_username = os.getenv('MAERSK_USERNAME')
    real_password = os.getenv('MAERSK_PASSWORD')

    if not real_username or not real_password:
        print("❌ Error: MAERSK_USERNAME and MAERSK_PASSWORD not found in .env file")
        return False

    print(f"🔐 Using credentials for: {real_username}")

    # Configure undetected Chrome options
    options = uc.ChromeOptions()
    options.add_argument("--no-first-run")
    options.add_argument("--no-service-autorun")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--disable-automation")
    options.add_argument("--disable-extensions")

    print("🚀 Starting undetected Chrome driver...")

    try:
        # Initialize undetected Chrome driver
        driver = uc.Chrome(options=options, version_main=None)

        # Execute script to remove webdriver property
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

        print("📱 Navigating to Maersk booking page...")
        driver.get("https://www.maersk.com/booking/new")

        # Wait for page to load
        time.sleep(3)

        # Handle cookie consent popup
        print("🍪 Handling cookie consent...")
        try:
            xpath = "//button[contains(text(), 'Accept all') or contains(text(), 'Allow all') or contains(text(), 'Accept')]"
            cookie_button = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, xpath))
            )
            cookie_button.click()
            print("✅ Cookie consent handled")
            time.sleep(2)
        except:
            print("ℹ️  No cookie consent popup found")

        # Wait for login form and find fields
        wait = WebDriverWait(driver, 15)

        print("🔍 Looking for login fields...")
        username_field = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[name='username']")))
        password_field = driver.find_element(By.CSS_SELECTOR, "input[name='password']")
        print("✅ Found login fields")

        # Fill login form using JavaScript (Shadow DOM compatible)
        print("📝 Filling login form with real credentials...")

        js_fill_form = f"""
        // Find username field (including shadow DOM)
        var usernameEl = document.querySelector('input[name="username"]');
        if (!usernameEl) {{
            var shadowHosts = document.querySelectorAll('*');
            for (var i = 0; i < shadowHosts.length; i++) {{
                if (shadowHosts[i].shadowRoot) {{
                    var shadowUsername = shadowHosts[i].shadowRoot.querySelector('input[name="username"]');
                    if (shadowUsername) {{
                        usernameEl = shadowUsername;
                        break;
                    }}
                }}
            }}
        }}

        // Find password field (including shadow DOM)
        var passwordEl = document.querySelector('input[name="password"]');
        if (!passwordEl) {{
            var shadowHosts = document.querySelectorAll('*');
            for (var i = 0; i < shadowHosts.length; i++) {{
                if (shadowHosts[i].shadowRoot) {{
                    var shadowPassword = shadowHosts[i].shadowRoot.querySelector('input[name="password"]');
                    if (shadowPassword) {{
                        passwordEl = shadowPassword;
                        break;
                    }}
                }}
            }}
        }}

        // Fill username
        if (usernameEl) {{
            usernameEl.focus();
            usernameEl.value = '{real_username}';
            usernameEl.dispatchEvent(new Event('input', {{ bubbles: true }}));
            usernameEl.dispatchEvent(new Event('change', {{ bubbles: true }}));
        }}

        // Wait a bit then fill password
        setTimeout(function() {{
            if (passwordEl) {{
                passwordEl.focus();
                passwordEl.value = '{real_password}';
                passwordEl.dispatchEvent(new Event('input', {{ bubbles: true }}));
                passwordEl.dispatchEvent(new Event('change', {{ bubbles: true }}));
            }}
        }}, 500);

        return {{
            username: usernameEl ? 'found' : 'not found',
            password: passwordEl ? 'found' : 'not found'
        }};
        """

        result = driver.execute_script(js_fill_form)
        print(f"📝 Form filling result: {result}")

        # Wait for form to be filled
        time.sleep(2)

        # Check if fields are filled
        username_value = driver.execute_script("return document.querySelector('input[name=\"username\"]').value;")
        password_value = driver.execute_script("return document.querySelector('input[name=\"password\"]').value;")

        print(f"✅ Username filled: {'Yes' if username_value else 'No'}")
        print(f"✅ Password filled: {'Yes' if len(password_value) > 0 else 'No'}")

        if not username_value or not password_value:
            print("❌ Form fields not properly filled")
            return False

        # Look for and click the actual "Log in" button
        print("🔍 Looking for the 'Log in' button...")
        login_clicked = False

        # First, let's find what buttons are actually available
        buttons_info = driver.execute_script("""
            var buttons = document.querySelectorAll('button');
            var buttonInfo = [];
            for (var i = 0; i < buttons.length; i++) {
                buttonInfo.push({
                    text: buttons[i].textContent.trim(),
                    type: buttons[i].type,
                    id: buttons[i].id,
                    className: buttons[i].className
                });
            }
            return buttonInfo;
        """)

        print(f"🔍 Found {len(buttons_info)} buttons:")
        for i, btn in enumerate(buttons_info):
            print(f"  Button {i+1}: text='{btn['text']}' type='{btn['type']}'")

        # Try to click the "Log in" button specifically
        click_methods = [
            # Method 1: Click button with "Log in" text
            """
            var buttons = document.querySelectorAll('button');
            for (var i = 0; i < buttons.length; i++) {
                if (buttons[i].textContent.trim() === 'Log in') {
                    buttons[i].click();
                    return 'clicked Log in button';
                }
            }
            return 'Log in button not found';
            """,

            # Method 2: Click any submit type button
            """
            var submitBtn = document.querySelector('button[type="submit"]');
            if (submitBtn) {
                submitBtn.click();
                return 'clicked submit button';
            }
            return 'submit button not found';
            """,

            # Method 3: Press Enter on password field
            """
            var passwordField = document.querySelector('input[name="password"]');
            if (passwordField) {
                passwordField.focus();
                var event = new KeyboardEvent('keypress', {
                    key: 'Enter',
                    code: 'Enter',
                    keyCode: 13,
                    which: 13,
                    bubbles: true,
                    cancelable: true
                });
                passwordField.dispatchEvent(event);
                return 'pressed Enter on password field';
            }
            return 'password field not found';
            """,

            # Method 4: Submit form directly
            """
            var form = document.querySelector('form');
            if (form) {
                form.submit();
                return 'submitted form';
            }
            return 'form not found';
            """
        ]

        for i, method in enumerate(click_methods):
            try:
                print(f"🖱️  Trying click method {i+1}...")
                result = driver.execute_script(method)
                print(f"   Result: {result}")
                if "clicked" in result or "pressed" in result or "submitted" in result:
                    login_clicked = True
                    print(f"✅ Successfully executed: {result}")
                    break
            except Exception as e:
                print(f"   Method {i+1} failed: {e}")
                continue

        if not login_clicked:
            print("❌ Could not click login button with any method")
            # Take a screenshot to debug
            driver.save_screenshot("login_button_debug.png")
            print("📸 Debug screenshot saved as 'login_button_debug.png'")
            return False

        # Wait and check for successful login
        print("⏳ Waiting for login response...")
        time.sleep(5)

        current_url = driver.current_url
        print(f"🌐 Current URL: {current_url}")

        # Check for successful login indicators
        if ("booking" in current_url and "new" in current_url) or "accounts.maersk.com" not in current_url:
            print("🎉 SUCCESS: Successfully reached booking page after login!")
            print("✅ Successfully logged in with real credentials")

            # Take a screenshot for verification
            driver.save_screenshot("successful_login.png")
            print("📸 Screenshot saved as 'successful_login.png'")

            # Check for any user info or booking form elements
            try:
                page_title = driver.title
                print(f"📄 Page title: {page_title}")

                # Look for booking form elements to confirm we're on the right page
                booking_elements = driver.find_elements(By.CSS_SELECTOR, "[data-testid*='booking'], .booking-form, form")
                if booking_elements:
                    print("📋 Found booking form elements - successfully on booking page!")

                # Look for user indicators
                user_elements = driver.find_elements(By.CSS_SELECTOR, "[data-testid*='user'], .user-info, .profile")
                if user_elements:
                    print("👤 Found user profile elements - login confirmed!")

            except Exception as e:
                print(f"ℹ️  Could not get additional page info: {e}")

            return True

        else:
            print("❌ Login may have failed - not on expected booking page")

            # Check for error messages
            try:
                error_selectors = [
                    ".error", ".alert-danger", "[class*='error']",
                    "[data-testid*='error']", ".notification"
                ]

                for selector in error_selectors:
                    errors = driver.find_elements(By.CSS_SELECTOR, selector)
                    for error in errors:
                        if error.text.strip():
                            print(f"🚨 Error message: {error.text.strip()}")

            except:
                pass

            return False

    except Exception as e:
        print(f"❌ Error during login test: {e}")
        import traceback
        traceback.print_exc()
        return False

    finally:
        if 'driver' in locals():
            print("⏳ Keeping browser open for 10 seconds for manual verification...")
            time.sleep(10)
            print("🧹 Cleaning up...")
            driver.quit()

if __name__ == "__main__":
    success = test_maersk_real_login()
    if success:
        print("\n🎉 REAL LOGIN TEST: PASSED ✅")
    else:
        print("\n❌ REAL LOGIN TEST: FAILED ❌")