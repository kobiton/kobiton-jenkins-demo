# Direct setup (no Kobiton plugin)

Jenkins keeps the Kobiton login in its credential store, hands it to the test as environment variables, and the test talks to Kobiton's Appium endpoint like any other Appium server.

## 1. Add the Kobiton credential

Manage Jenkins -> Credentials -> System -> Global -> Add Credentials

- Kind: Username with password
- Username: your Kobiton username
- Password: your Kobiton API key (Kobiton portal -> Settings -> API Keys). Not your portal password.
- ID: `kobiton-api`

## 2. Create the job

New Item -> Pipeline

- Definition: Pipeline script from SCM
- SCM: Git, this repository's URL
- Script Path: `Jenkinsfile.direct`
- Save

## 3. Run it

The first "Build Now" on a new job only registers the parameters (a Jenkins quirk). After that, use Build with Parameters:

| Parameter | What to set |
|---|---|
| `KOBITON_SERVER_URL` | `https://api.kobiton.com/wd/hub` for cloud, or your Standalone endpoint (see `standalone-configuration.md`) |
| `KOBITON_DEVICE_NAME` | A device name, wildcards allowed. `Galaxy*` picks any Galaxy. `*` picks any Android device |
| `KOBITON_PLATFORM_VERSION` | Android version, wildcards allowed. `1*` = Android 10 or newer. Avoid `*` on shared clouds: it can pick a very old device |
| `KOBITON_DEVICE_GROUP` | `ORGANIZATION` for your private devices, `KOBITON` for public cloud devices |
| `KOBITON_CREDENTIALS_ID` | Leave as `kobiton-api` unless you used a different ID |
| `PYTHON` | `python3`, or the full path to a Python 3.9+ on the agent |

## 4. What you should see

Console output ends with something like:

```
tests/test_mobile_web.py::test_open_public_page Kobiton session id: 9055344
PASSED
1 passed in 11.5s
Finished: SUCCESS
```

Open the Kobiton portal -> Sessions and find that session ID. You get the video, device logs, and a screenshot per command.

The Jenkins build page also shows a Test Result link (from the JUnit file). A failing assertion fails the build.

## How the test connects

`tests/test_mobile_web.py` builds the Appium URL as `https://<username>:<apikey>@<host>/wd/hub` and sets W3C capabilities with the `appium:` prefix. The only Kobiton-specific parts are the `appium:deviceGroup`, `appium:sessionName` and `appium:captureScreenshots` capabilities. Your existing Appium/pytest framework needs the same three things: the URL with credentials, the device capabilities, and a session name so you can find the run in the portal.
