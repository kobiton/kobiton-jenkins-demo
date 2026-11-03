"""
Kobiton native-app smoke test for Jenkins (plugin pipeline).
The Kobiton Jenkins plugin uploads the app and sets KOBITON_APP_ID
(kobiton-store:<appId> or kobiton-store:v<versionId>). This test installs and
launches that app on a real Android device and waits until that app's own package shows up in
the UI hierarchy, so a green result means the app really launched, not just that the device has a screen.

Env vars:
  KOBITON_USERNAME, KOBITON_API_KEY, KOBITON_APP_ID -> set by the Kobiton plugin (or Jenkinsfile)
  KOBITON_APP_PACKAGE  -> Android package name of the app under test, default com.kobiton.expensetracker
  KOBITON_SERVER_URL   -> default https://api.kobiton.com/wd/hub, Standalone: https://<your-host>/wd/hub
  KOBITON_DEVICE_NAME  -> default Galaxy*  (wildcards OK)
  KOBITON_PLATFORM_VERSION -> default 1* (prefix match: Android 10 to 19). Set your exact version
  KOBITON_DEVICE_GROUP -> ORGANIZATION (private devices) or KOBITON (public cloud)

Uses Kobiton's default Appium runtime with appium:-prefixed capabilities. If your environment is
set to Basic Appium 2, see the Kobiton guide for the kobiton: prefix changes.
"""
import os
import time
import pytest
from appium import webdriver
from appium.options.common import AppiumOptions


@pytest.fixture
def driver():
    user = os.environ["KOBITON_USERNAME"]
    key = os.environ["KOBITON_API_KEY"]
    base = os.environ.get("KOBITON_SERVER_URL", "https://api.kobiton.com/wd/hub")
    url = base.replace("://", f"://{user}:{key}@", 1)

    opts = AppiumOptions()
    opts.set_capability("platformName", "Android")
    opts.set_capability("appium:app", os.environ["KOBITON_APP_ID"])
    opts.set_capability("appium:deviceName", os.environ.get("KOBITON_DEVICE_NAME", "Galaxy*"))
    opts.set_capability("appium:platformVersion", os.environ.get("KOBITON_PLATFORM_VERSION", "1*"))
    opts.set_capability("appium:deviceGroup", os.environ.get("KOBITON_DEVICE_GROUP", "ORGANIZATION"))
    opts.set_capability("appium:deviceOrientation", "portrait")
    opts.set_capability("appium:captureScreenshots", True)
    opts.set_capability("appium:newCommandTimeout", 120)
    opts.set_capability("appium:sessionName", "Jenkins plugin - app smoke")
    opts.set_capability("appium:sessionDescription", f"Jenkins {os.environ.get('BUILD_TAG', 'local run')}")

    d = webdriver.Remote(url, options=opts)
    print("Kobiton session id:", (d.capabilities or {}).get("kobitonSessionId"))
    yield d
    d.quit()


def test_app_launches(driver):
    # Kobiton installed the app from the Apps Repository and launched it. Wait until the app's own
    # package name appears in the UI hierarchy. The launcher or a system dialog would not contain it.
    # (driver.current_package is not supported on Kobiton's default runtime, so we read page_source.)
    package = os.environ.get("KOBITON_APP_PACKAGE", "com.kobiton.expensetracker")
    deadline = time.time() + 60
    source = ""
    while time.time() < deadline:
        source = driver.page_source
        if package in source:
            break
        time.sleep(3)
    assert package in source, f"{package} never appeared in the UI hierarchy (got {len(source)} chars)"
    print("App on screen:", package)
