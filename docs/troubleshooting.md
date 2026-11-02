# Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `Authorization Required` or `The credential you entered was not authorized` | Wrong username or API key, or password used instead of API key | Recreate the `kobiton-api` credential with the API key from the portal (Settings -> API Keys) |
| `Scripts not permitted to use staticMethod hudson.util.Secret fromString` | Groovy sandbox, plugin pipeline | Approve the signature once under Manage Jenkins -> In-process Script Approval |
| `expects class hudson.util.Secret but received class java.lang.String` | Passing the API key as a plain string to the plugin wrapper | Use `hudson.util.Secret.fromString(...)` as in `Jenkinsfile.plugin` |
| `KeyError: 'KOBITON_USERNAME'` | Plugin wrapper only sets `USERNAME`/`API_KEY`; the `KOBITON_*` names come from the upload step | Map the variables when skipping upload (the Jenkinsfile does) |
| Build with Parameters is greyed out, or a build runs with old defaults | New job or changed parameters | Run Build Now once, then Build with Parameters |
| `cp: '' : No such file` in Stage APK | `APK_PATH` empty | Set `APK_PATH`, or set `UPLOAD_NEW_VERSION = false` |
| `POST /session` hangs for minutes, session shows a permission dialog | App targets an old Android SDK (below 23) and Android 13+ shows the legacy permission review on first launch | Use an app built against a current SDK. Kobiton's old sample APKs (`ContactManager.apk`, `com.dozuki.ifixit.apk`) hit this |
| `Mobile command 'mobile: getCurrentPackage' is not implemented` | Not supported on Kobiton's default Appium runtime | Assert on `driver.page_source` or find an element instead of `driver.current_package` |
| `Missing webSocketDebuggerUrl` on a web test | Device too old for the Chrome automation stack (seen on Android 8) | Narrow `KOBITON_PLATFORM_VERSION` (e.g. `1*`) or name a specific device |
| `No device available` / session queued | Device name pattern matches no free device, or wrong device group | Widen `KOBITON_DEVICE_NAME` to `*`, check `KOBITON_DEVICE_GROUP`, check the device is online and not booked in the portal |
| `python3: command not found` on the agent | Python not on the agent PATH for Jenkins | Set the `PYTHON` parameter to the full path (e.g. `/opt/homebrew/bin/python3` or `/usr/bin/python3.11`) |
| `pip install` fails: proxy or certificate | Agent cannot reach PyPI | Configure `pip.conf` with your proxy/index mirror, or pre-install the packages on the agent and drop the venv lines |
| TLS error against a Standalone host | Internal CA not trusted | `REQUESTS_CA_BUNDLE` for Python, JVM truststore for the plugin (see `standalone-configuration.md`) |
| Session exists in the portal but the test failed | Assertion failed after the device was reached | Open the session, step through the command screenshots; the test itself is the problem, not the integration |

## Where to look

- Jenkins console output: look for `Kobiton session id: <n>`
- Kobiton portal -> Sessions -> that ID: video, device log, per-command screenshots, desired capabilities as received
- Jenkins build page -> Test Result: pytest results from `results/junit.xml`
