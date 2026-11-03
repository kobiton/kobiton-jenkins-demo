# Plugin setup (kobiton-integration plugin)

Read this if you want to compare the plugin against the direct pipeline. The recommended starting point is `direct-appium-setup.md`.

The plugin adds two things to Jenkins: a credentials wrapper and an "upload app to Apps Repository" step. `Jenkinsfile.plugin` uses both, then runs the same pytest/Appium test approach as the direct pipeline.

## Limits to know before you start

Verified in the plugin source (version 41.v8c170177e47d):

- **The upload step reads the APK on the Jenkins controller, not the agent.** The pipeline copies `APK_PATH` into the agent's workspace, then the plugin reads that workspace path on the controller. So upload only works when the agent is the controller or shares its workspace folder. On separate agents run with `UPLOAD_NEW_VERSION = false`. Do not work around this by adding executors to the controller.
- **The upload step stores the Kobiton API key in plain text on the build record** (in the build's `build.xml` on the controller). Nothing in a Jenkinsfile can change that. Keep it in mind if your security team reviews build data.
- **The Standalone URL is one controller-wide setting.** Two plugin jobs with different URLs running at the same time (or someone pressing Validate in the UI while a job runs) can clash.
- **Upload against a Kobiton Standalone environment is not yet validated by Kobiton.** Kobiton has an open internal ticket on it. Until Kobiton confirms it, run this pipeline with `UPLOAD_NEW_VERSION = false` on Standalone; that exercises the credentials wrapper only.

## 1. Install the plugin

Manage Jenkins -> Plugins -> Available plugins -> search `Kobiton` -> install `kobiton-integration`. Requires Jenkins 2.387.3 or later and the Jackson 2 API plugin.

If your Jenkins cannot reach the public update center, you need the plugin's `.hpi` and its dependencies (Jackson 2 API and what that pulls in). The Jenkins plugin installation manager tool can build that bundle. Upload under Manage Jenkins -> Plugins -> Advanced settings -> Deploy Plugin, then restart.

## 2. Add the Kobiton credential

Same as the direct setup: a Username with password credential, ID `kobiton-api`, username = Kobiton username, password = Kobiton API key.

## 3. One-time script approval (Pipeline jobs only)

The plugin was written for Freestyle jobs. In a Pipeline its `apiKey` field must be a `hudson.util.Secret`, so the Jenkinsfile converts the credential with `hudson.util.Secret.fromString(...)`. The Groovy sandbox blocks that call until an admin approves it once:

1. Run the job once. It fails with "Scripts not permitted to use staticMethod hudson.util.Secret fromString".
2. Manage Jenkins -> In-process Script Approval -> Approve next to `staticMethod hudson.util.Secret fromString java.lang.String`.
3. Run again.

The approval is controller-wide, not per job. If your Jenkins policy does not allow script approvals, use a Freestyle job instead: Build Environment -> tick Kobiton, enter username/API key, add the "Upload application to Kobiton Apps Repository" build step, then an Execute shell step with the pytest commands from the Jenkinsfile.

## 4. Create the job

New Item -> Pipeline -> Pipeline script from SCM -> this repo -> Script Path `Jenkinsfile.plugin`.

## 5. Run it

On a brand new job the first Build Now runs with empty defaults and stops at the "Check parameters" stage. That is expected. Then Build with Parameters:

| Parameter | What to set |
|---|---|
| `KOBITON_APP_ID` | Numeric app ID from the App tile in the Kobiton portal (Apps). Required |
| `UPLOAD_NEW_VERSION` | `true` to have the plugin upload `APK_PATH` as a new version of that app before testing. `false` to test the version already there. Use `false` on Standalone until Kobiton validates the upload step there |
| `APK_PATH` | Path to the APK on the agent that runs the build (see limits above). In a real pipeline this is the artifact from your build stage |
| `KOBITON_APP_PACKAGE` | Android package name of the app. The test waits for it to appear on screen. Default `com.kobiton.expensetracker` |
| `KOBITON_DEVICE_NAME`, `KOBITON_PLATFORM_VERSION`, `KOBITON_DEVICE_GROUP`, `KOBITON_SERVER_URL`, `PYTHON` | Same as the direct pipeline |
| `KOBITON_STANDALONE_URL` | Blank for cloud. For Standalone, the API base URL, no trailing slash (see `standalone-configuration.md`) |

## 6. What you should see

With `UPLOAD_NEW_VERSION = true` on cloud:

```
Upload application to Apps Repository successfully. Application details: {appId='690059', versionId='781429'}.
App under test: kobiton-store:690059
tests/test_mobile_app.py::test_app_launches Kobiton session id: 9055721
PASSED
Finished: SUCCESS
```

The new version appears under the app in the portal's Apps page, and the session shows the app being installed and launched on the device.

## Environment variables the plugin sets

| Set by | Variables |
|---|---|
| Credentials wrapper | `USERNAME`, `API_KEY` |
| Upload step | `KOBITON_USERNAME`, `KOBITON_API_KEY`, `KOBITON_APP_ID` |

Note the names differ. If you skip the upload step, the Jenkinsfile maps `USERNAME`/`API_KEY` across inside the shell step.

`KOBITON_APP_ID` is set from the upload response: `kobiton-store:<appId>` when the response carries an app ID (adding a version to an existing app), otherwise `kobiton-store:v<versionId>`. Both are valid `appium:app` values. The app-level form resolves to the latest version at session time, so if two uploads race, the session may not get the exact build this job uploaded.
