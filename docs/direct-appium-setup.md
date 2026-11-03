# Direct setup (no Kobiton plugin)

Jenkins keeps the Kobiton login in its credential store, hands it to the test as environment variables, and the test talks to Kobiton's Appium endpoint like any other Appium server.

## 1. Add the Kobiton credential

Manage Jenkins -> Credentials -> System -> Global (or the folder that will hold the job) -> Add Credentials

- Kind: Username with password
- Username: your Kobiton username
- Password: your Kobiton API key (Kobiton portal -> Settings -> API Keys). Not your portal password.
- ID: `kobiton-api`

This credential is for Kobiton only. If the repo is in a private Git server, the job needs a separate SCM credential for the checkout.

## 2. Create the job

New Item -> Pipeline

- Definition: Pipeline script from SCM
- SCM: Git, this repository's URL (and an SCM credential if the repo is private)
- Script Path: `Jenkinsfile.direct`
- Save

## 3. Run it

On a brand new job, click Build Now once. Jenkins does not know the parameters until the Jenkinsfile has run, so that first build uses the cloud defaults and fails against a Standalone environment. That is expected; ignore it. From then on use Build with Parameters:

| Parameter | What to set |
|---|---|
| `KOBITON_SERVER_URL` | `https://api.kobiton.com/wd/hub` for cloud, or your Standalone endpoint (see `standalone-configuration.md`) |
| `KOBITON_DEVICE_NAME` | A device name, wildcards allowed. `Galaxy*` picks any Galaxy. `*` picks any Android device |
| `KOBITON_PLATFORM_VERSION` | Android version, prefix match. `1*` matches 10 to 19, `14` matches exactly 14. Set the version you have. Avoid `*` on a shared cloud: it can pick a very old device |
| `KOBITON_DEVICE_GROUP` | `ORGANIZATION` for your private devices, `KOBITON` for public cloud devices |
| `SMOKE_URL`, `SMOKE_TITLE` | Page the device loads and text expected in its title. Defaults: `https://example.com`, `Example Domain`. If your devices have no public internet, point this at an internal page |
| `KOBITON_CREDENTIALS_ID` | Leave as `kobiton-api` unless you used a different ID |
| `PYTHON` | `python3`, or the full path to a Python 3.10+ on the agent |

## 4. What you should see

Console output ends with something like:

```
tests/test_mobile_web.py::test_open_public_page Kobiton session id: 9055727
PASSED
1 passed, 1 warning in 7.19s
Finished: SUCCESS
```

The one warning is selenium noting that the username and API key are embedded in the Appium URL. It is expected.

Open the Kobiton portal -> Sessions and find that session ID. You get the video, device logs, and a screenshot per command.

The Jenkins build page also shows a Test Result link (from the JUnit file). A failing assertion fails the build.

## How the test connects

`tests/test_mobile_web.py` builds the Appium URL as `https://<username>:<apikey>@<host>/wd/hub` and sets W3C capabilities with the `appium:` prefix. The only Kobiton-specific parts are the `appium:deviceGroup`, `appium:sessionName` and `appium:captureScreenshots` capabilities. Your existing Appium/pytest framework needs the same three things: the URL with credentials, the device capabilities, and a session name so you can find the run in the portal.

The samples use Kobiton's default Appium runtime. If your environment runs Basic Appium 2, use `kobiton:runtime`, the `kobiton:` prefix for Kobiton capabilities and `appium:automationName` as described in the Kobiton guide.
