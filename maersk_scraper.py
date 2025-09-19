#!/usr/bin/env python3
"""
Maersk Web Scraper for getting shipping quotes
Uses Selenium to automate the Maersk Spot website
"""

import time
import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from dotenv import load_dotenv

load_dotenv()


class MaerskScraper:
    def __init__(self, headless: bool = True):
        """Initialize the Maersk scraper with Chrome WebDriver"""
        self.driver = None
        self.headless = headless
        self.logged_in = False
        self.username = os.getenv("MAERSK_USERNAME")
        self.password = os.getenv("MAERSK_PASSWORD")
        self.setup_driver()

    def setup_driver(self):
        """Set up Chrome WebDriver with appropriate options"""
        chrome_options = Options()

        if self.headless:
            chrome_options.add_argument("--headless")

        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

        # Install and setup ChromeDriver automatically
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        self.driver.implicitly_wait(5)  # Reduced timeout
        self.driver.set_page_load_timeout(30)  # Add page load timeout

    def login(self) -> bool:
        """Login to Maersk website"""
        try:
            print("🔐 Logging into Maersk...")

            # Navigate to the booking page (this should trigger login)
            self.driver.get("https://www.maersk.com/booking/new")

            # Wait for page to load
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )

            # Handle cookies if present
            self._handle_cookies()

            # Look for login form or login button
            login_selectors = [
                "button:contains('Log in')",
                "button:contains('Sign in')",
                "a:contains('Log in')",
                "a:contains('Sign in')",
                "[data-testid*='login']",
                "[data-testid*='signin']",
                ".login-button",
                ".signin-button",
                "#login",
                "#signin"
            ]

            login_triggered = False
            for selector in login_selectors:
                try:
                    login_element = WebDriverWait(self.driver, 5).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                    )
                    login_element.click()
                    print("✅ Clicked login button")
                    login_triggered = True
                    break
                except:
                    continue

            if not login_triggered:
                print("ℹ️ No login button found, checking if already logged in or login form is visible")

            # Wait a moment for login form to appear
            time.sleep(3)

            # Try to find and fill login form
            return self._fill_login_form()

        except Exception as e:
            print(f"❌ Login failed: {e}")
            return False

    def _fill_login_form(self) -> bool:
        """Fill in the login form with credentials"""
        try:
            # Look for username/email field
            username_selectors = [
                "input[type='email']",
                "input[name='email']",
                "input[name='username']",
                "input[placeholder*='email']",
                "input[placeholder*='Email']",
                "input[data-testid*='email']",
                "input[data-testid*='username']",
                "#email",
                "#username"
            ]

            username_field = None
            for selector in username_selectors:
                try:
                    username_field = WebDriverWait(self.driver, 5).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                    )
                    break
                except:
                    continue

            if not username_field:
                print("❌ Could not find username/email field")
                return False

            # Fill username
            username_field.clear()
            username_field.send_keys(self.username)
            print("✅ Filled username")

            # Look for password field
            password_selectors = [
                "input[type='password']",
                "input[name='password']",
                "input[placeholder*='password']",
                "input[placeholder*='Password']",
                "input[data-testid*='password']",
                "#password"
            ]

            password_field = None
            for selector in password_selectors:
                try:
                    password_field = self.driver.find_element(By.CSS_SELECTOR, selector)
                    break
                except:
                    continue

            if not password_field:
                print("❌ Could not find password field")
                return False

            # Fill password
            password_field.clear()
            password_field.send_keys(self.password)
            print("✅ Filled password")

            # Submit form
            submit_selectors = [
                "button[type='submit']",
                "button:contains('Log in')",
                "button:contains('Sign in')",
                "input[type='submit']",
                "[data-testid*='submit']",
                "[data-testid*='login']"
            ]

            for selector in submit_selectors:
                try:
                    submit_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                    submit_button.click()
                    print("✅ Clicked submit button")
                    break
                except:
                    continue

            # Wait for login to complete
            time.sleep(5)

            # Check if login was successful
            if self._verify_login():
                self.logged_in = True
                print("✅ Login successful!")
                return True
            else:
                print("❌ Login appears to have failed")
                return False

        except Exception as e:
            print(f"❌ Error filling login form: {e}")
            return False

    def _verify_login(self) -> bool:
        """Verify that login was successful"""
        try:
            # Look for indicators that we're logged in
            logged_in_indicators = [
                "button:contains('Log out')",
                "button:contains('Sign out')",
                ".user-menu",
                ".account-menu",
                "[data-testid*='logout']",
                "[data-testid*='account']"
            ]

            for selector in logged_in_indicators:
                try:
                    element = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if element.is_displayed():
                        return True
                except:
                    continue

            # Also check if we're redirected to a logged-in area
            current_url = self.driver.current_url
            if "dashboard" in current_url or "account" in current_url or "booking" in current_url:
                return True

            return False

        except Exception as e:
            print(f"⚠️ Error verifying login: {e}")
            return False

    def get_quotes(self, origin: str, destination: str, container_type: str = "40ft",
                   departure_date: Optional[str] = None) -> Dict:
        """
        Scrape quotes from Maersk Spot website

        Args:
            origin: Origin port (e.g., "Bengaluru (KARNATAKA), India")
            destination: Destination port (e.g., "Jebel Ali, United Arab Emirates")
            container_type: Container type (default: "40ft")
            departure_date: Departure date in YYYY-MM-DD format

        Returns:
            Dictionary containing quotes data
        """
        try:
            print(f"🚢 Getting quotes for {origin} → {destination}")

            # Login first if not already logged in
            if not self.logged_in:
                if not self.login():
                    raise Exception("Failed to login to Maersk website")

            # Navigate to booking page (we should already be there from login)
            if "booking/new" not in self.driver.current_url:
                self.driver.get("https://www.maersk.com/booking/new")
                WebDriverWait(self.driver, 15).until(
                    EC.presence_of_element_located((By.TAG_NAME, "body"))
                )

            # Fill in the quote form
            self._fill_quote_form(origin, destination, container_type, departure_date)

            # Submit and wait for results
            quotes = self._submit_and_get_results()

            return {
                "route": f"{origin} → {destination}",
                "origin": origin,
                "destination": destination,
                "container_type": container_type,
                "quotes": quotes,
                "timestamp": datetime.now().isoformat(),
                "status": "success"
            }

        except Exception as e:
            print(f"❌ Error scraping quotes: {str(e)}")
            return {
                "route": f"{origin} → {destination}",
                "quotes": [],
                "error": str(e),
                "timestamp": datetime.now().isoformat(),
                "status": "error"
            }

    def _handle_cookies(self):
        """Handle cookie consent dialog"""
        try:
            # Wait a bit for cookie dialog to appear
            time.sleep(3)

            # Look for Maersk-specific cookie buttons (from the screenshot)
            cookie_selectors = [
                "button:contains('Allow all')",
                "button:contains('Essential only')",
                "[data-testid='cookie-accept']",
                "[data-testid='accept-all']",
                "button[id*='cookie']",
                "button[class*='cookie']",
                ".cookie-accept",
                "#accept-cookies",
                "button:contains('Accept')",
                "button:contains('Allow')"
            ]

            # Try to find and click cookie buttons
            for selector in cookie_selectors:
                try:
                    # Use XPath for text-based selectors
                    if "contains(" in selector:
                        text = selector.split("'")[1]  # Extract text
                        xpath = f"//button[contains(text(), '{text}')]"
                        button = self.driver.find_element(By.XPATH, xpath)
                    else:
                        button = self.driver.find_element(By.CSS_SELECTOR, selector)

                    if button.is_displayed():
                        button.click()
                        print(f"✅ Clicked cookie button: {selector}")
                        time.sleep(2)
                        return
                except:
                    continue

            print("ℹ️ No cookie dialog buttons found, continuing...")

        except Exception as e:
            print(f"ℹ️ Cookie handling error: {e}")

    def _fill_quote_form(self, origin: str, destination: str, container_type: str, departure_date: Optional[str]):
        """Fill in the quote request form"""

        # Wait for and fill origin
        print("📍 Filling origin...")
        origin_input = WebDriverWait(self.driver, 15).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "input[placeholder*='origin'], input[placeholder*='From'], input[data-testid*='origin']"))
        )
        origin_input.clear()
        origin_input.send_keys(origin)
        time.sleep(2)

        # Select first suggestion
        try:
            suggestion = WebDriverWait(self.driver, 5).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, ".suggestion, .autocomplete-item, .dropdown-item"))
            )
            suggestion.click()
        except:
            print("ℹ️ No origin suggestions appeared")

        # Fill destination
        print("📍 Filling destination...")
        destination_input = WebDriverWait(self.driver, 10).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "input[placeholder*='destination'], input[placeholder*='To'], input[data-testid*='destination']"))
        )
        destination_input.clear()
        destination_input.send_keys(destination)
        time.sleep(2)

        # Select first suggestion
        try:
            suggestion = WebDriverWait(self.driver, 5).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, ".suggestion, .autocomplete-item, .dropdown-item"))
            )
            suggestion.click()
        except:
            print("ℹ️ No destination suggestions appeared")

        # Set departure date if provided
        if departure_date:
            print(f"📅 Setting departure date: {departure_date}")
            try:
                date_input = self.driver.find_element(By.CSS_SELECTOR, "input[type='date'], input[placeholder*='date']")
                date_input.clear()
                date_input.send_keys(departure_date)
            except:
                print("ℹ️ Could not set departure date")

        print("✅ Form filled successfully")

    def _submit_and_get_results(self) -> List[Dict]:
        """Submit the form and extract quote results"""

        # Look for submit button
        print("🔍 Looking for submit button...")
        submit_selectors = [
            "button[type='submit']",
            "button:contains('Search')",
            "button:contains('Get')",
            "button:contains('Quote')",
            ".search-button",
            ".submit-button",
            "[data-testid*='search']",
            "[data-testid*='submit']"
        ]

        submitted = False
        for selector in submit_selectors:
            try:
                button = WebDriverWait(self.driver, 5).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                )
                button.click()
                print("✅ Submitted form")
                submitted = True
                break
            except:
                continue

        if not submitted:
            print("❌ Could not find submit button")
            return []

        # Wait for results to load
        print("⏳ Waiting for results...")
        time.sleep(5)

        # Extract quotes
        return self._extract_quotes()

    def _extract_quotes(self) -> List[Dict]:
        """Extract quote information from the results page"""
        quotes = []

        try:
            # Wait for quote results to appear
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".quote, .result, .option, .booking-option"))
            )

            # Find quote containers
            quote_elements = self.driver.find_elements(By.CSS_SELECTOR, ".quote, .result, .option, .booking-option, .shipping-option")

            print(f"📊 Found {len(quote_elements)} potential quotes")

            for i, element in enumerate(quote_elements[:5]):  # Limit to first 5 quotes
                try:
                    quote = self._extract_single_quote(element, i)
                    if quote:
                        quotes.append(quote)
                except Exception as e:
                    print(f"⚠️ Error extracting quote {i}: {e}")
                    continue

            # NO FALLBACK - Only return real data or empty list

        except TimeoutException:
            print("❌ No quote results found on page")
            # NO FALLBACK - Return empty list

        return quotes

    def _extract_single_quote(self, element, index: int) -> Optional[Dict]:
        """Extract data from a single quote element"""

        quote = {
            "id": index,
            "vessel_name": "Unknown",
            "voyage": "N/A",
            "departure_date": None,
            "arrival_date": None,
            "transit_time": "N/A",
            "price": {"amount": 0, "currency": "USD"},
            "service_type": "Maersk Spot"
        }

        # Extract price
        price_text = self._extract_text(element, [
            ".price", ".cost", ".amount", ".total",
            "[data-testid*='price']", "[class*='price']"
        ])

        if price_text:
            quote["price"] = self._parse_price(price_text)

        # Extract vessel name
        vessel_text = self._extract_text(element, [
            ".vessel", ".ship", ".vessel-name",
            "[data-testid*='vessel']", "[class*='vessel']"
        ])
        if vessel_text:
            quote["vessel_name"] = vessel_text

        # Extract dates
        date_text = self._extract_text(element, [
            ".date", ".departure", ".arrival",
            "[data-testid*='date']", "[class*='date']"
        ])

        # Extract transit time
        transit_text = self._extract_text(element, [
            ".transit", ".duration", ".time",
            "[data-testid*='transit']", "[class*='transit']"
        ])
        if transit_text:
            quote["transit_time"] = transit_text

        return quote if quote["price"]["amount"] > 0 else None

    def _extract_text(self, element, selectors: List[str]) -> Optional[str]:
        """Extract text using multiple selectors"""
        for selector in selectors:
            try:
                sub_element = element.find_element(By.CSS_SELECTOR, selector)
                text = sub_element.text.strip()
                if text:
                    return text
            except:
                continue
        return None

    def _parse_price(self, price_text: str) -> Dict:
        """Parse price text and extract amount and currency"""
        import re

        # Remove extra whitespace and common formatting
        price_text = re.sub(r'\s+', ' ', price_text.strip())

        # Look for currency and amount patterns
        patterns = [
            r'USD\s*([0-9,]+\.?[0-9]*)',
            r'\$\s*([0-9,]+\.?[0-9]*)',
            r'([0-9,]+\.?[0-9]*)\s*USD',
            r'([0-9,]+\.?[0-9]*)'
        ]

        for pattern in patterns:
            match = re.search(pattern, price_text)
            if match:
                amount_str = match.group(1).replace(',', '')
                try:
                    amount = float(amount_str)
                    return {"amount": amount, "currency": "USD"}
                except:
                    continue

        return {"amount": 0, "currency": "USD"}


    def close(self):
        """Close the browser driver"""
        if self.driver:
            self.driver.quit()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


def test_login():
    """Test the login functionality"""
    with MaerskScraper(headless=True) as scraper:  # Use headless for faster testing
        print("Testing login...")
        login_success = scraper.login()
        print(f"Login result: {login_success}")

        if login_success:
            print("✅ Login test successful!")
            print(f"Current URL: {scraper.driver.current_url}")
        else:
            print("❌ Login test failed!")
            print(f"Current URL: {scraper.driver.current_url}")

        return login_success

def test_scraper():
    """Test the scraper with Bengaluru to Jebel Ali route"""
    with MaerskScraper(headless=False) as scraper:  # Set to False to see the browser
        result = scraper.get_quotes(
            origin="Bengaluru (KARNATAKA), India",
            destination="Jebel Ali, United Arab Emirates",
            container_type="40ft"
        )

        print("\n" + "="*50)
        print("SCRAPING RESULTS")
        print("="*50)
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    # Test login first
    test_login()