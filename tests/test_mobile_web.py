"""
Minimal Kobiton smoke test for Jenkins (no Kobiton plugin).
Opens Chrome on a real Android device, loads a public page, checks the title.

Env vars (all injected by Jenkins):
  KOBITON_USERNAME, KOBITON_API_KEY   -> from Jenkins Credentials
  KOBITON_SERVER_URL                  -> default https://api.kobiton.com/wd/hub
                                         Standalone: https://<your-host>/wd/hub
  KOBITON_DEVICE_NAME                 -> default Galaxy*  (wildcards OK)
  KOBITON_PLATFORM_VERSION            -> default 1* (prefix match: Android 10 to 19). Set your exact version
  KOBITON_DEVICE_GROUP                -> ORGANIZATION (private devices) or KOBITON (public cloud)
  SMOKE_URL, SMOKE_TITLE              -> page to load and text expected in its title
                                         (default https://example.com / "Example Domain")

These samples use Kobiton's default Appium runtime with appium:-prefixed capabilities.
If your environment is set to Basic Appium 2, see the Kobiton guide for the kobiton: prefix changes.
"""
import os
import pytest
from appium import webdriver
from appium.options.common import AppiumOptions
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


@pytest.fixture
def driver():
    user = os.environ["KOBITON_USERNAME"]
    key = os.environ["KOBITON_API_KEY"]
    base = os.environ.get("KOBITON_SERVER_URL", "https://api.kobiton.com/wd/hub")
    url = base.replace("://", f"://{user}:{key}@", 1)

    opts = AppiumOptions()
    opts.set_capability("platformName", "Android")
    opts.set_capability("browserName", "chrome")
    opts.set_capability("appium:deviceName", os.environ.get("KOBITON_DEVICE_NAME", "Galaxy*"))
    opts.set_capability("appium:platformVersion", os.environ.get("KOBITON_PLATFORM_VERSION", "1*"))
    opts.set_capability("appium:deviceGroup", os.environ.get("KOBITON_DEVICE_GROUP", "ORGANIZATION"))
    opts.set_capability("appium:deviceOrientation", "portrait")
    opts.set_capability("appium:captureScreenshots", True)
    opts.set_capability("appium:sessionName", "Jenkins direct - mobile web smoke")
    opts.set_capability("appium:sessionDescription", f"Jenkins {os.environ.get('BUILD_TAG', 'local run')}")

    d = webdriver.Remote(url, options=opts)
    kob_id = (d.capabilities or {}).get("kobitonSessionId")
    print("Kobiton session id:", kob_id)
    yield d
    d.quit()


def test_open_public_page(driver):
    url = os.environ.get("SMOKE_URL", "https://example.com")
    expected = os.environ.get("SMOKE_TITLE", "Example Domain")
    driver.get(url)
    # Wait for the page to finish loading before checking the title
    WebDriverWait(driver, 30).until(EC.title_contains(expected))
    assert expected in driver.title
