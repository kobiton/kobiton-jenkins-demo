# Plugin setup (kobiton-integration plugin)

The plugin adds two things to Jenkins: a credentials wrapper and an "upload app to Apps Repository" step. `Jenkinsfile.plugin` uses both, then runs the same pytest/Appium test approach as the direct pipeline.

## 1. Install the plugin

Manage Jenkins -> Plugins -> Available plugins -> search `Kobiton` -> install `kobiton-integration`. Requires Jenkins 2.387.3 or later and the Jackson 2 API plugin (installed automatically).

If your Jenkins cannot reach the public update center, download the `.hpi` from https://plugins.jenkins.io/kobiton-integration/ and upload it under Manage Jenkins -> Plugins -> Advanced settings -> Deploy Plugin, then restart.

## 2. Add the Kobiton credential

Same as the direct setup: a Username with password credential, ID `kobiton-api`, username = Kobiton username, password = Kobiton API key.

## 3. One-time script approval (Pipeline jobs only)

The plugin was written for Freestyle jobs. In a Pipeline its `apiKey` field must be a `hudson.util.Secret`, so the Jenkinsfile converts the credential with `hudson.util.Secret.fromString(...)`. The Groovy sandbox blocks that call until an admin approves it once:

1. Run the job once. It fails with "Scripts not permitted to use staticMethod hudson.util.Secret fromString".
2. Manage Jenkins -> In-process Script Approval -> Approve next to `staticMethod hudson.util.Secret fromString java.lang.String`.
3. Run again.

If your Jenkins policy does not allow script approvals, use a Freestyle job instead: Build Environment -> tick Kobiton, enter username/API key, add the "Upload application to Kobiton Apps Repository" build step, then an Execute shell step with the pytest commands from the Jenkinsfile.

## 4. Create the job

New Item -> Pipeline -> Pipeline script from SCM -> this repo -> Script Path `Jenkinsfile.plugin`.

## 5. Run it

First "Build Now" registers the parameters. Then Build with Parameters:

| Parameter | What to set |
|---|---|
| `KOBITON_APP_ID` | Numeric app ID from the App tile in the Kobiton portal (Apps). Required |
| `UPLOAD_NEW_VERSION` | `true` to have the plugin upload `APK_PATH` as a new version of that app before testing. `false` to test the version already there |
| `APK_PATH` | Path to the APK on the Jenkins agent. In a real pipeline this is the artifact from your build stage |
| `KOBITON_DEVICE_NAME`, `KOBITON_PLATFORM_VERSION`, `KOBITON_DEVICE_GROUP`, `KOBITON_SERVER_URL`, `PYTHON` | Same as the direct pipeline |
| `KOBITON_STANDALONE_URL` | Blank for cloud. For Standalone, the API base URL (see `standalone-configuration.md`) |

## 6. What you should see

With `UPLOAD_NEW_VERSION = true`:

```
Upload application to Apps Repository successfully. Application details: {appId='690059', versionId='781390'}.
App under test: kobiton-store:690059
tests/test_mobile_app.py::test_app_launches Kobiton session id: 9055470
PASSED
Finished: SUCCESS
```

The new version appears under the app in the portal's Apps page, and the session shows the app being installed and launched on the device.

## Environment variables the plugin sets

| Set by | Variables |
|---|---|
| Credentials wrapper | `USERNAME`, `API_KEY` |
| Upload step | `KOBITON_USERNAME`, `KOBITON_API_KEY`, `KOBITON_APP_ID` |

Note the names differ. If you skip the upload step, map `USERNAME`/`API_KEY` yourself (the Jenkinsfile does this). `KOBITON_APP_ID` is `kobiton-store:v<versionId>` for a brand new app and `kobiton-store:<appId>` when adding a version to an existing app; both are valid `appium:app` values.
