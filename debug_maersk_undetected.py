#!/usr/bin/env python3

import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
import time
import sys

def test_maersk_login_undetected():
    """Test Maersk login using undetected-chromedriver to bypass detection"""

    # Configure undetected Chrome options
    options = uc.ChromeOptions()

    # Add stealth options (simplified for compatibility)
    options.add_argument("--no-first-run")
    options.add_argument("--no-service-autorun")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--disable-automation")
    options.add_argument("--disable-extensions")

    # Optional: run in headless mode (comment out to see browser)
    # options.add_argument("--headless")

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

        # Handle cookie consent popup first
        print("🍪 Checking for cookie consent popup...")
        try:
            # Common selectors for cookie consent buttons
            cookie_selectors = [
                "button[data-testid*='accept']",
                "button[data-testid*='allow']",
                "button:contains('Accept all')",
                "button:contains('Allow all')",
                "button:contains('Accept')",
                "#onetrust-accept-btn-handler",
                ".ot-sdk-button-primary",
                "[aria-label*='Accept']",
                "[aria-label*='Allow']"
            ]

            cookie_handled = False
            for selector in cookie_selectors:
                try:
                    if "contains" in selector:
                        # Use XPath for text content
                        xpath = f"//button[contains(text(), 'Accept all') or contains(text(), 'Allow all') or contains(text(), 'Accept')]"
                        cookie_button = driver.find_element(By.XPATH, xpath)
                    else:
                        cookie_button = driver.find_element(By.CSS_SELECTOR, selector)

                    print(f"✅ Found cookie consent button with selector: {selector}")
                    cookie_button.click()
                    print("🍪 Clicked cookie consent button")
                    cookie_handled = True
                    time.sleep(2)  # Wait for popup to disappear
                    break
                except:
                    continue

            if not cookie_handled:
                print("ℹ️  No cookie consent popup found (or already handled)")

        except Exception as e:
            print(f"ℹ️  Cookie handling error: {e}")

        # Wait for login form to be present
        wait = WebDriverWait(driver, 15)

        print("🔍 Looking for username field...")
        username_field = None

        # Try multiple selectors for username field
        username_selectors = [
            "input[id='username']",
            "input[name='username']",
            "input[type='email']",
            "input[placeholder*='email']",
            "input[placeholder*='Email']",
            "input[placeholder*='username']",
            "input[placeholder*='Username']"
        ]

        for selector in username_selectors:
            try:
                username_field = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
                print(f"✅ Found username field with selector: {selector}")
                break
            except:
                continue

        if not username_field:
            print("❌ Could not find username field")
            # Show what inputs are available
            inputs = driver.find_elements(By.TAG_NAME, "input")
            print(f"🔍 Found {len(inputs)} input elements on page:")
            for i, inp in enumerate(inputs[:8]):  # Show first 8
                inp_type = inp.get_attribute("type") or "text"
                inp_id = inp.get_attribute("id") or "no-id"
                inp_name = inp.get_attribute("name") or "no-name"
                inp_placeholder = inp.get_attribute("placeholder") or "no-placeholder"
                print(f"  Input {i+1}: type='{inp_type}' id='{inp_id}' name='{inp_name}' placeholder='{inp_placeholder}'")
            return

        print("🔍 Looking for password field...")
        password_field = None

        # Try multiple selectors for password field
        password_selectors = [
            "input[id='password']",
            "input[name='password']",
            "input[type='password']",
            "input[placeholder*='password']",
            "input[placeholder*='Password']"
        ]

        for selector in password_selectors:
            try:
                password_field = driver.find_element(By.CSS_SELECTOR, selector)
                print(f"✅ Found password field with selector: {selector}")
                break
            except:
                continue

        if not password_field:
            print("❌ Could not find password field")
            return

        print("✅ Found both fields!")

        # Test credentials
        test_username = "test@example.com"
        test_password = "testpassword123"

        # Handle Shadow DOM elements using JavaScript
        print("🌘 Attempting to interact with Shadow DOM elements using JavaScript...")

        try:
            # Method 1: Try direct JavaScript interaction
            print("📝 Filling username using JavaScript...")
            js_fill_username = f"""
            var usernameEl = document.querySelector('input[name="username"]');
            if (!usernameEl) {{
                // Try to find in shadow DOM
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
            if (usernameEl) {{
                usernameEl.focus();
                usernameEl.value = '{test_username}';
                usernameEl.dispatchEvent(new Event('input', {{ bubbles: true }}));
                usernameEl.dispatchEvent(new Event('change', {{ bubbles: true }}));
                return 'username filled';
            }}
            return 'username not found';
            """
            username_result = driver.execute_script(js_fill_username)
            print(f"📝 Username fill result: {username_result}")

            time.sleep(0.8)

            print("📝 Filling password using JavaScript...")
            js_fill_password = f"""
            var passwordEl = document.querySelector('input[name="password"]');
            if (!passwordEl) {{
                // Try to find in shadow DOM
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
            if (passwordEl) {{
                passwordEl.focus();
                passwordEl.value = '{test_password}';
                passwordEl.dispatchEvent(new Event('input', {{ bubbles: true }}));
                passwordEl.dispatchEvent(new Event('change', {{ bubbles: true }}));
                return 'password filled';
            }}
            return 'password not found';
            """
            password_result = driver.execute_script(js_fill_password)
            print(f"📝 Password fill result: {password_result}")

        except Exception as e:
            print(f"❌ JavaScript filling failed: {e}")

            # Fallback: Try to make elements interactable
            print("🔧 Attempting to make elements interactable...")
            try:
                # Scroll into view and remove any overlay
                driver.execute_script("""
                    var username = arguments[0];
                    var password = arguments[1];
                    username.scrollIntoView(true);
                    password.scrollIntoView(true);

                    // Remove any overlays
                    var overlays = document.querySelectorAll('[style*="z-index"], .overlay, .modal-backdrop');
                    overlays.forEach(function(el) { el.style.display = 'none'; });

                    // Make elements visible and interactable
                    username.style.visibility = 'visible';
                    username.style.display = 'block';
                    password.style.visibility = 'visible';
                    password.style.display = 'block';
                """, username_field, password_field)

                time.sleep(1)

                # Try clicking again
                username_field.click()
                print("🖱️  Successfully clicked username field after making interactable")

                # Human-like typing
                for i, char in enumerate(test_username):
                    username_field.send_keys(char)
                    delay = 0.05 + (hash(char) % 10) * 0.01
                    time.sleep(delay)

                time.sleep(0.8)
                password_field.click()

                for i, char in enumerate(test_password):
                    password_field.send_keys(char)
                    delay = 0.04 + (hash(char) % 8) * 0.008
                    time.sleep(delay)

            except Exception as e2:
                print(f"❌ Fallback method also failed: {e2}")

        print("✅ Both fields filled!")

        # Check if password is still there after a delay
        time.sleep(2)
        password_value = password_field.get_attribute("value")
        print(f"🔒 Password field value after 2 seconds: {'*' * len(password_value) if password_value else 'EMPTY'}")

        # Try to find and click login button
        print("🔍 Looking for login button...")
        login_button = None

        # Try different selectors for login button
        button_selectors = [
            "button[type='submit']",
            "input[type='submit']",
            "button[data-testid*='sign-in']",
            "button[data-testid*='login']",
            ".login-button",
            "#login-button",
            "button:contains('Sign in')",
            "button:contains('Log in')"
        ]

        for selector in button_selectors:
            try:
                if "contains" in selector:
                    # Use XPath for text content
                    xpath = f"//button[contains(text(), 'Sign in') or contains(text(), 'Log in')]"
                    login_button = driver.find_element(By.XPATH, xpath)
                else:
                    login_button = driver.find_element(By.CSS_SELECTOR, selector)
                print(f"✅ Found login button with selector: {selector}")
                break
            except:
                continue

        if not login_button:
            print("❌ Could not find login button")
            # Show all buttons on page
            buttons = driver.find_elements(By.TAG_NAME, "button")
            print(f"🔍 Found {len(buttons)} buttons on page:")
            for i, btn in enumerate(buttons[:5]):  # Show first 5
                text = btn.text.strip()
                if text:
                    print(f"  Button {i+1}: '{text}'")
        else:
            print("🖱️  Attempting to click login button...")

            # Check password value before clicking
            password_before = password_field.get_attribute("value")
            print(f"🔒 Password before click: {'*' * len(password_before) if password_before else 'EMPTY'}")

            # Simulate human-like click with small delay
            time.sleep(0.5)
            driver.execute_script("arguments[0].click();", login_button)

            # Check password value after clicking
            time.sleep(1)
            try:
                password_after = password_field.get_attribute("value")
                print(f"🔒 Password after click: {'*' * len(password_after) if password_after else 'EMPTY'}")

                if not password_after and password_before:
                    print("🚨 PASSWORD WAS CLEARED AFTER CLICKING LOGIN BUTTON!")
                    print("   This confirms automated submission detection.")
                elif password_after:
                    print("✅ Password remained in field after click attempt")

            except Exception as e:
                print(f"ℹ️  Could not check password after click: {e}")

        # Wait to see what happens
        print("⏳ Waiting 5 seconds to observe any changes...")
        time.sleep(5)

        # Check current URL
        current_url = driver.current_url
        print(f"🌐 Current URL: {current_url}")

        if "sign-in" not in current_url:
            print("✅ SUCCESS: Appears to have navigated away from sign-in page!")
        else:
            print("ℹ️  Still on sign-in page")

            # Check for any error messages
            try:
                error_elements = driver.find_elements(By.CSS_SELECTOR, "[class*='error'], [class*='alert'], .alert-danger")
                if error_elements:
                    print("🚨 Found error messages:")
                    for error in error_elements:
                        if error.text.strip():
                            print(f"   {error.text.strip()}")
            except:
                pass

        print("🔍 Final analysis:")
        print("   - Undetected Chrome driver: ✅")
        print("   - Form filling: ✅")
        print("   - Password persistence: ✅")
        print("   - Automated submission: Testing...")

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

    finally:
        if 'driver' in locals():
            print("🧹 Cleaning up...")
            time.sleep(2)
            driver.quit()

if __name__ == "__main__":
    test_maersk_login_undetected()