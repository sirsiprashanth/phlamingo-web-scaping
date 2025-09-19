#!/usr/bin/env python3
"""
Step-by-step login debugging for Maersk
Watch each step happen in real-time
"""

import os
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from webdriver_manager.chrome import ChromeDriverManager
from dotenv import load_dotenv

load_dotenv()

class DebugMaerskLogin:
    def __init__(self):
        self.driver = None
        self.username = os.getenv("MAERSK_USERNAME")
        self.password = os.getenv("MAERSK_PASSWORD")
        self.setup_driver()

    def setup_driver(self):
        """Set up Chrome with visible browser"""
        chrome_options = Options()
        # NO headless - we want to see what happens
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--window-size=1920,1080")

        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        self.driver.implicitly_wait(3)  # Short timeout for quick failures

    def step_1_navigate(self):
        """Step 1: Navigate to login page"""
        print("\n" + "="*50)
        print("🚀 STEP 1: Navigating to Maersk booking page")
        print("="*50)

        try:
            self.driver.get("https://www.maersk.com/booking/new")
            print(f"✅ Navigated to: {self.driver.current_url}")
            print(f"📄 Page title: {self.driver.title}")

            print("✅ Navigation complete - continuing automatically...")
            return True

        except Exception as e:
            print(f"❌ Navigation failed: {e}")
            return False

    def step_2_handle_cookies(self):
        """Step 2: Handle cookie dialog"""
        print("\n" + "="*50)
        print("🍪 STEP 2: Handling cookie dialog")
        print("="*50)

        try:
            # Look for cookie dialog
            print("🔍 Looking for cookie dialog...")

            # Wait a moment for cookie dialog to appear
            time.sleep(2)

            # Try to find cookie buttons
            cookie_buttons = [
                ("XPath", "//button[contains(text(), 'Allow all')]"),
                ("XPath", "//button[contains(text(), 'Essential only')]"),
                ("XPath", "//button[contains(text(), 'Accept')]"),
                ("CSS", "button[id*='cookie']"),
                ("CSS", "button[class*='cookie']"),
            ]

            found_button = False
            for method, selector in cookie_buttons:
                try:
                    if method == "XPath":
                        elements = self.driver.find_elements(By.XPATH, selector)
                    else:
                        elements = self.driver.find_elements(By.CSS_SELECTOR, selector)

                    for element in elements:
                        if element.is_displayed():
                            print(f"✅ Found cookie button: {selector}")
                            print(f"📝 Button text: '{element.text}'")

                            # Auto-click "Allow all" or "Accept" buttons
                            if any(text in element.text.lower() for text in ['allow all', 'accept', 'essential only']):
                                element.click()
                                print("✅ Auto-clicked cookie button!")
                                time.sleep(2)
                                found_button = True
                                break

                    if found_button:
                        break

                except Exception as e:
                    print(f"⚠️ Error with selector {selector}: {e}")
                    continue

            if not found_button:
                print("ℹ️ No cookie dialog found or user chose not to click")

            print("✅ Cookie handling complete - continuing automatically...")
            return True

        except Exception as e:
            print(f"❌ Cookie handling failed: {e}")
            return False

    def step_3_find_login_form(self):
        """Step 3: Find login form elements (Shadow DOM aware)"""
        print("\n" + "="*50)
        print("🔍 STEP 3: Finding login form elements (Shadow DOM)")
        print("="*50)

        try:
            # Wait for page to fully load
            print("⏳ Waiting for form to load...")
            time.sleep(3)

            # Look for shadow DOM elements using JavaScript
            print("🔍 Looking for username field in Shadow DOM...")
            username_script = """
                const usernameComponent = document.querySelector('mc-input[data-test="username-input"]');
                if (usernameComponent && usernameComponent.shadowRoot) {
                    const input = usernameComponent.shadowRoot.querySelector('input');
                    return input;
                }
                return null;
            """

            username_field = self.driver.execute_script(username_script)
            if username_field:
                print("✅ Found username field in Shadow DOM")
                print(f"📝 Placeholder: '{username_field.get_attribute('placeholder')}'")
                print(f"📝 ID: '{username_field.get_attribute('id')}'")
            else:
                print("❌ Username field not found in Shadow DOM")

            print("\n🔍 Looking for password field in Shadow DOM...")
            password_script = """
                const passwordComponent = document.querySelector('mc-input[data-test="password-input"]');
                if (passwordComponent && passwordComponent.shadowRoot) {
                    const input = passwordComponent.shadowRoot.querySelector('input');
                    return input;
                }
                return null;
            """

            password_field = self.driver.execute_script(password_script)
            if password_field:
                print("✅ Found password field in Shadow DOM")
                print(f"📝 Placeholder: '{password_field.get_attribute('placeholder')}'")
                print(f"📝 ID: '{password_field.get_attribute('id')}'")
            else:
                print("❌ Password field not found in Shadow DOM")

            print("\n🔍 Looking for login button...")
            # Click the mc-button element directly, not the inner button
            login_button = None
            try:
                login_button = self.driver.find_element(By.CSS_SELECTOR, 'mc-button[data-test="submit-button"]')
                if login_button:
                    print("✅ Found login button (mc-button component)")
                    print(f"📝 Button text: '{login_button.text or 'Log in'}'")
                else:
                    print("❌ Login button not found")
            except Exception as e:
                print(f"❌ Error finding login button: {e}")

            # Summary
            print(f"\n📊 SHADOW DOM FORM ELEMENTS FOUND:")
            print(f"  Username field: {'✅' if username_field else '❌'}")
            print(f"  Password field: {'✅' if password_field else '❌'}")
            print(f"  Login button: {'✅' if login_button else '❌'}")

            self.username_field = username_field
            self.password_field = password_field
            self.login_button = login_button

            print("✅ Form elements detected - continuing automatically...")
            return username_field and password_field and login_button

        except Exception as e:
            print(f"❌ Form detection failed: {e}")
            return False

    def step_4_fill_form(self):
        """Step 4: Fill the login form using Selenium native methods"""
        print("\n" + "="*50)
        print("✏️ STEP 4: Filling login form (Selenium native method)")
        print("="*50)

        try:
            print(f"🔑 Using credentials:")
            print(f"  Username: {self.username}")
            print(f"  Password: {'*' * len(self.password) if self.password else 'None'}")

            # Get Shadow DOM inputs using JavaScript, then use Selenium to interact
            print("\n📝 Getting Shadow DOM input references...")

            # Get the actual input elements from Shadow DOM
            get_inputs_script = """
                const usernameComponent = document.querySelector('mc-input[data-test="username-input"]');
                const passwordComponent = document.querySelector('mc-input[data-test="password-input"]');

                window.usernameInput = null;
                window.passwordInput = null;

                if (usernameComponent && usernameComponent.shadowRoot) {
                    window.usernameInput = usernameComponent.shadowRoot.querySelector('input');
                }

                if (passwordComponent && passwordComponent.shadowRoot) {
                    window.passwordInput = passwordComponent.shadowRoot.querySelector('input');
                }

                return {
                    usernameFound: window.usernameInput !== null,
                    passwordFound: window.passwordInput !== null
                };
            """

            result = self.driver.execute_script(get_inputs_script)
            print(f"🔍 Shadow DOM inputs found: {result}")

            if not (result.get('usernameFound') and result.get('passwordFound')):
                print("❌ Could not access Shadow DOM inputs")
                return False

            # Fill username using minimal approach - DON'T clear first!
            print("\n📝 Filling username with minimal approach...")
            fill_username_script = f"""
                if (window.usernameInput) {{
                    window.usernameInput.focus();
                    window.usernameInput.value = '{self.username}';
                    window.usernameInput.dispatchEvent(new Event('input', {{ bubbles: true }}));
                    return window.usernameInput.value === '{self.username}';
                }}
                return false;
            """

            username_success = self.driver.execute_script(fill_username_script)
            if username_success:
                print("✅ Username filled successfully")
            else:
                print("❌ Failed to fill username")

            time.sleep(1)

            # Fill password using minimal approach - DON'T clear first!
            print("\n📝 Filling password with minimal approach...")
            fill_password_script = f"""
                if (window.passwordInput) {{
                    // Try the most minimal approach - just set value, no focus, no events
                    window.passwordInput.value = '{self.password}';

                    // Immediately check if it was set and stayed
                    const immediate = window.passwordInput.value === '{self.password}';

                    // Wait a tiny bit and check again
                    setTimeout(() => {{
                        window.passwordStillThere = window.passwordInput.value === '{self.password}';
                    }}, 10);

                    return {{
                        success: immediate,
                        actualValue: window.passwordInput.value,
                        expectedValue: '{self.password}',
                        immediateCheck: immediate
                    }};
                }}
                return {{ success: false, error: 'passwordInput not found' }};
            """

            password_result = self.driver.execute_script(fill_password_script)
            print(f"🔍 Password fill result: {password_result}")

            if password_result.get('success'):
                print("✅ Password filled and verified successfully")
                password_success = True
            else:
                print("❌ Failed to fill password or password didn't persist")
                password_success = False

            # Check password immediately after filling (no delay)
            print("\n🔍 Checking password immediately after filling...")
            immediate_check = self.driver.execute_script("""
                if (window.passwordInput) {
                    return window.passwordInput.value.length > 0 ? 'still_present' : 'already_missing';
                }
                return 'input_not_found';
            """)
            print(f"📝 Password immediately after filling: {immediate_check}")

            # Wait and check again
            print("⏳ Waiting 1 second...")
            time.sleep(1)

            print("🔍 Checking password after 1 second delay...")
            delayed_check = self.driver.execute_script("""
                if (window.passwordInput) {
                    return {
                        hasValue: window.passwordInput.value.length > 0,
                        value: window.passwordInput.value,
                        length: window.passwordInput.value.length
                    };
                }
                return 'input_not_found';
            """)
            print(f"📝 Password after delay: {delayed_check}")

            # Full verification
            print("\n🔍 Full form verification...")
            verify_script = """
                const results = {};
                if (window.usernameInput) {
                    results.username = window.usernameInput.value;
                }
                if (window.passwordInput) {
                    results.password = window.passwordInput.value.length > 0 ? 'present' : 'missing';
                    results.passwordValue = window.passwordInput.value;
                }
                return results;
            """

            verification = self.driver.execute_script(verify_script)
            print(f"📝 Username retained: {verification.get('username', 'NOT FOUND')}")
            print(f"📝 Password retained: {verification.get('password', 'NOT FOUND')}")
            print(f"📝 Password actual value: '{verification.get('passwordValue', 'NOT FOUND')}'")

            # Check for error messages
            print("\n🔍 Checking for error messages...")
            self._check_for_errors()

            print("✅ Form filling complete - ready for keyboard simulation...")
            return username_success and password_success

        except Exception as e:
            print(f"❌ Form filling failed: {e}")
            return False

    def _check_for_errors(self):
        """Check for error messages on the form"""
        try:
            error_script = """
                const errors = [];
                const errorElements = document.querySelectorAll('mc-error[visible=""], mc-error[invalid=""]');
                errorElements.forEach(el => {
                    if (el.textContent && el.textContent.trim()) {
                        errors.push(el.textContent.trim());
                    }
                });
                return errors;
            """

            errors = self.driver.execute_script(error_script)
            if errors:
                print("🔴 ERROR MESSAGES FOUND:")
                for error in errors:
                    print(f"   ❌ {error}")
            else:
                print("✅ No error messages found")

        except Exception as e:
            print(f"⚠️ Error checking for messages: {e}")

    def _analyze_form_state(self):
        """Deep analysis of form state to understand login failure"""
        try:
            analysis_script = """
                const analysis = {
                    formState: {},
                    validationState: {},
                    buttonState: {},
                    networkRequests: []
                };

                // Check form fields
                const usernameComponent = document.querySelector('mc-input[data-test="username-input"]');
                const passwordComponent = document.querySelector('mc-input[data-test="password-input"]');
                const submitButton = document.querySelector('mc-button[data-test="submit-button"]');

                if (usernameComponent && usernameComponent.shadowRoot) {
                    const usernameInput = usernameComponent.shadowRoot.querySelector('input');
                    analysis.formState.username = {
                        value: usernameInput.value,
                        placeholder: usernameInput.placeholder,
                        required: usernameInput.required,
                        disabled: usernameInput.disabled,
                        readonly: usernameInput.readOnly,
                        validity: usernameInput.validity.valid
                    };
                }

                if (passwordComponent && passwordComponent.shadowRoot) {
                    const passwordInput = passwordComponent.shadowRoot.querySelector('input');
                    analysis.formState.password = {
                        hasValue: passwordInput.value.length > 0,
                        placeholder: passwordInput.placeholder,
                        required: passwordInput.required,
                        disabled: passwordInput.disabled,
                        readonly: passwordInput.readOnly,
                        validity: passwordInput.validity.valid
                    };
                }

                if (submitButton) {
                    analysis.buttonState = {
                        disabled: submitButton.disabled,
                        text: submitButton.textContent,
                        type: submitButton.type,
                        classes: submitButton.className
                    };
                }

                // Check for any validation messages
                const validationElements = document.querySelectorAll('[role="alert"], .error, .validation-error, mc-error');
                analysis.validationState.messages = Array.from(validationElements).map(el => el.textContent.trim()).filter(text => text);

                // Check if form is submittable
                const form = document.querySelector('form');
                if (form) {
                    analysis.formState.formValid = form.checkValidity();
                }

                return analysis;
            """

            analysis = self.driver.execute_script(analysis_script)

            print("📊 FORM STATE ANALYSIS:")
            print(f"  Username field: {analysis.get('formState', {}).get('username', 'NOT FOUND')}")
            print(f"  Password field: {analysis.get('formState', {}).get('password', 'NOT FOUND')}")
            print(f"  Submit button: {analysis.get('buttonState', 'NOT FOUND')}")
            print(f"  Validation messages: {analysis.get('validationState', {}).get('messages', [])}")

            if analysis.get('formState', {}).get('formValid') is not None:
                print(f"  Form validity: {'✅ Valid' if analysis['formState']['formValid'] else '❌ Invalid'}")

        except Exception as e:
            print(f"⚠️ Error in form analysis: {e}")

    def step_5_submit_login(self):
        """Step 5: Submit login using pure Selenium keyboard simulation"""
        print("\n" + "="*50)
        print("⌨️ STEP 5: Submitting login (Pure Selenium Tab + Enter)")
        print("="*50)

        try:
            print("🎯 Using pure Selenium keyboard simulation (Tab + Enter)...")

            # Re-fill and focus password field right before submission
            refill_script = f"""
                if (window.passwordInput) {{
                    // Re-fill password to ensure it's present
                    window.passwordInput.value = '{self.password}';
                    window.passwordInput.focus();

                    // Verify it's there
                    const hasValue = window.passwordInput.value.length > 0;
                    return hasValue ? 'password_refilled_and_focused' : 'refill_failed';
                }}
                return 'password_input_not_found';
            """

            refill_result = self.driver.execute_script(refill_script)
            print(f"🔍 Password refill and focus: {refill_result}")

            if 'failed' in refill_result or 'not_found' in refill_result:
                print("❌ Could not refill/focus password field")
                return False

            # Try Tab + Enter simulation using Selenium send_keys to password field directly
            print("⌨️ Attempting Selenium send_keys Tab + Enter to password field...")

            try:
                # Execute JavaScript to get the actual password input element
                password_element_script = """
                    if (window.passwordInput) {
                        // Make the shadow DOM input accessible to Selenium
                        window.passwordInput.id = 'selenium-password-target';
                        return true;
                    }
                    return false;
                """

                element_ready = self.driver.execute_script(password_element_script)
                if element_ready:
                    # Now use Selenium to send keys directly to that element
                    password_input = self.driver.execute_script("return window.passwordInput;")

                    # Use Selenium's send_keys on the Shadow DOM element
                    self.driver.execute_script("""
                        arguments[0].focus();
                    """, password_input)

                    # Send Tab + Enter using ActionChains on the focused element
                    actions = ActionChains(self.driver)
                    actions.send_keys(Keys.TAB)     # Tab to submit button
                    actions.pause(0.5)              # Brief pause for tab navigation
                    actions.send_keys(Keys.RETURN)  # Press Enter to submit
                    actions.perform()

                    print("✅ Selenium Tab + Enter sent to password field")
                else:
                    print("❌ Could not access password field for Selenium keys")

            except Exception as e:
                print(f"❌ Selenium keys failed: {e}")

                # Final fallback to button click
                print("🔄 Final fallback to button click...")
                try:
                    submit_button = self.driver.find_element(By.CSS_SELECTOR, 'mc-button[data-test="submit-button"]')
                    submit_button.click()
                    print("✅ Fallback button click executed")
                except Exception as e2:
                    print(f"❌ All submission methods failed: {e2}")

            print("⏳ Waiting for login to process...")
            time.sleep(5)

            current_url = self.driver.current_url
            print(f"📍 Current URL: {current_url}")
            print(f"📄 Current title: {self.driver.title}")

            # Check if URL changed (better success detection)
            if "/auth/login" not in current_url:
                print("✅ URL changed - login likely succeeded!")
                success = True
            else:
                print("❌ Still on login page - checking for errors...")
                success = False
                # Check for error messages after failed submission
                print("\n🔍 Checking for error messages after submission...")
                self._check_for_errors()

                # Deep form inspection to understand why login fails
                print("\n🔬 Deep form analysis...")
                self._analyze_form_state()

            # Additional security check - ensure no credentials in URL
            if "password" in current_url.lower() or "username" in current_url.lower():
                print("🚨 SECURITY ALERT: Credentials may be exposed in URL!")
                print(f"🔍 URL: {current_url}")
            else:
                print("🔒 Security check passed - no credentials in URL")

            print("✅ Secure login submission complete")
            return success

        except Exception as e:
            print(f"❌ Secure login submission failed: {e}")
            return False

    def step_6_verify_login(self):
        """Step 6: Verify login success"""
        print("\n" + "="*50)
        print("🔍 STEP 6: Verifying login success")
        print("="*50)

        try:
            # Look for logged-in indicators
            indicators = [
                ("XPath", "//button[contains(text(), 'Log out')]"),
                ("XPath", "//button[contains(text(), 'Sign out')]"),
                ("CSS", ".user-menu"),
                ("CSS", ".account-menu"),
            ]

            success_found = False
            for method, selector in indicators:
                try:
                    if method == "XPath":
                        elements = self.driver.find_elements(By.XPATH, selector)
                    else:
                        elements = self.driver.find_elements(By.CSS_SELECTOR, selector)

                    for element in elements:
                        if element.is_displayed():
                            print(f"✅ Found login indicator: {selector}")
                            success_found = True
                            break

                except Exception as e:
                    continue

            # Check URL changes
            current_url = self.driver.current_url
            if any(keyword in current_url for keyword in ["dashboard", "account", "booking", "portal"]):
                print(f"✅ URL indicates login success: {current_url}")
                success_found = True

            if success_found:
                print("🎉 LOGIN APPEARS SUCCESSFUL!")
            else:
                print("❓ Login success unclear - manual verification needed")

            input("👀 Final check - is login successful? Press Enter to finish...")
            return success_found

        except Exception as e:
            print(f"❌ Login verification failed: {e}")
            return False

    def run_debug(self):
        """Run all debugging steps"""
        print("🧪 MAERSK LOGIN DEBUG SESSION")
        print("="*50)
        print("This will walk through each step of the login process")
        print("You can watch and verify each step manually")

        try:
            # Run each step
            if not self.step_1_navigate():
                return False

            if not self.step_2_handle_cookies():
                return False

            if not self.step_3_find_login_form():
                return False

            if not self.step_4_fill_form():
                return False

            if not self.step_5_submit_login():
                return False

            success = self.step_6_verify_login()

            print("\n" + "="*50)
            print("🏁 DEBUG SESSION COMPLETE")
            print("="*50)

            if success:
                print("✅ Login debugging successful!")
            else:
                print("❌ Issues found during login process")

            input("Press Enter to close browser...")

        except Exception as e:
            print(f"❌ Debug session failed: {e}")

        finally:
            if self.driver:
                self.driver.quit()

if __name__ == "__main__":
    debugger = DebugMaerskLogin()
    debugger.run_debug()