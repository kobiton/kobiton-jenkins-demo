# Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| First build on a new job fails, or stops at "Check parameters" | Jenkins does not know the parameters until the Jenkinsfile has run once, so the first Build Now uses the defaults | Expected. Use Build with Parameters from the second run |
| `Authorization Required` from the Appium endpoint | Wrong username or API key, or password used instead of API key, or the job ran with the cloud default URL against a Standalone key | Check the URL parameter first, then recreate the `kobiton-api` credential with the API key from the portal (Settings -> API Keys) |
| `Unauthorized API` from the plugin upload step | The plugin got an HTTP 404. `KOBITON_STANDALONE_URL` is wrong (host, missing `/v1`, trailing slash) or the Standalone routes differ from cloud. Not a credentials problem | Check the base URL. On Standalone, see `standalone-configuration.md`: the upload step is not yet validated there |
| `API call fail with status code: 401` from the plugin upload step | Wrong username or API key | Recreate the `kobiton-api` credential |
| `File not found` / `Fail while process uploading app` in the upload step | The plugin reads `APK_PATH` on the controller's disk, not the agent's workspace | Put the APK where the controller can read it, or run with `UPLOAD_NEW_VERSION = false` |
| `Scripts not permitted to use staticMethod hudson.util.Secret fromString` | Groovy sandbox, plugin pipeline | Approve the signature once under Manage Jenkins -> In-process Script Approval |
| `expects class hudson.util.Secret but received class java.lang.String` | Passing the API key as a plain string to the plugin wrapper | Use `hudson.util.Secret.fromString(...)` as in `Jenkinsfile.plugin` |
| `KOBITON_APP_ID must be the numeric app ID` | Empty or non-numeric app ID parameter | Set it to the number from the App tile in the Kobiton portal |
| `POST /session` hangs for minutes, session shows a permission dialog | App targets an old Android SDK (below 23) and Android 13+ shows the legacy permission review on first launch | Use an app built against a current SDK. Kobiton's old sample APKs (`ContactManager.apk`, `com.dozuki.ifixit.apk`) hit this |
| `Mobile command 'mobile: getCurrentPackage' is not implemented` | Not supported on Kobiton's default Appium runtime | Assert on `driver.page_source` or find an element instead of `driver.current_package` |
| `Missing webSocketDebuggerUrl` on a web test | Device too old for the Chrome automation stack (seen on Android 8) | Narrow `KOBITON_PLATFORM_VERSION` (e.g. `1*`) or name a specific device |
| Session created, then Chrome shows a network error or the title check fails | The device cannot reach `SMOKE_URL` (no public internet from the device lab) | Set `SMOKE_URL` and `SMOKE_TITLE` to an internal page |
| `No device available` / session queued | Device name or version pattern matches no free device, or wrong device group | Widen `KOBITON_DEVICE_NAME` or `KOBITON_PLATFORM_VERSION`, check `KOBITON_DEVICE_GROUP`, check the device is online and not booked in the portal |
| `python3: command not found` on the agent | Python not on the agent PATH for Jenkins | Set the `PYTHON` parameter to the full path (e.g. `/usr/bin/python3.11`) |
| `ensurepip is not available` when creating the venv | Debian/Ubuntu agent without the venv module | `apt install python3-venv` on the agent |
| `pip install` fails: proxy, certificate or no index | Agent cannot reach PyPI | See the offline options in `standalone-configuration.md` |
| TLS error against a Standalone host | Internal CA not trusted | `REQUESTS_CA_BUNDLE` for the Python step; controller JVM truststore for the plugin (see `standalone-configuration.md`) |
| `Test reports were found but none of them are new` | A failure before pytest ran left an old `results/junit.xml` | The pipelines clear `results/` before each run; if you edited that out, put it back |
| Session exists in the portal but the test failed | The device was reached; the failure is later | Open the session, find the failed command, check the screenshot, the device state and any transport error, then the assertion |

## Where to look

- Jenkins console output: look for `Kobiton session id: <n>`
- Kobiton portal -> Sessions -> that ID: video, device log, per-command screenshots, desired capabilities as received
- Jenkins build page -> Test Result: pytest results from `results/junit.xml`
