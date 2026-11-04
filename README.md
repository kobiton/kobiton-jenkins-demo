# Kobiton + Jenkins demo

Two small Jenkins pipelines that run an Appium test on a real Kobiton device. Same test framework (Python + pytest + Appium Python Client), two ways to connect Jenkins to Kobiton:

| Pipeline | File | What it shows |
|---|---|---|
| Direct | `Jenkinsfile.direct` | No Kobiton plugin. Jenkins Credentials hold the Kobiton login, pytest talks to the Kobiton Appium endpoint. Runs a mobile web test (Chrome on a real Android device). |
| Plugin | `Jenkinsfile.plugin` | Uses the official `kobiton-integration` Jenkins plugin to inject credentials and, optionally, upload an app build to the Kobiton Apps Repository. Runs a native app test on that app. |

Both publish JUnit results to Jenkins and leave the session (video, logs, and per-command screenshots for web sessions) in the Kobiton portal.

**Recommendation: use the direct pipeline.** It fits an existing Appium/pytest framework with no plugin dependency, works the same on Kobiton cloud and Standalone, and has none of the plugin limits listed below. The plugin pipeline is included so you can compare the two; treat it as an evaluation item, not the starting point.

## What the plugin does and does not do

The Kobiton Jenkins plugin gives you two things:

1. A build wrapper that holds the Kobiton username and API key (and a Standalone URL for on-prem).
2. A build step that uploads an app file to the Apps Repository and sets `KOBITON_APP_ID` for later steps.

It does not run tests. Test execution is identical with or without it. The same upload can also be done with two REST calls from any pipeline, so the plugin is a convenience, not a requirement.

Known limits of the plugin (version 41, verified in its source):
- The upload step reads the APK on the Jenkins controller, not the agent. With separate agents, the file must be on storage the controller can read.
- The upload step stores the API key in plain text on the build record.
- The Standalone URL is one controller-wide setting shared by every job using the plugin.
- Upload against a Kobiton Standalone environment is not yet validated by Kobiton. See `docs/standalone-configuration.md`.

## Sample app

The plugin pipeline needs an app in your Kobiton Apps Repository. Any Android app works. If you want the one this project was validated with, download the Kobiton Expense Tracker from the [Releases page](https://github.com/kobiton/kobiton-jenkins-demo/releases) (`kobiton-expense-tracker.apk`, package `com.kobiton.expensetracker`), upload it in the Kobiton portal under Apps, and use the number on its tile as `KOBITON_APP_ID`. The APK is a release asset rather than a tracked file because it is over GitHub's 100 MB file limit.

## Repo layout

```
Jenkinsfile.direct            Pipeline without the plugin
Jenkinsfile.plugin            Pipeline with the plugin
requirements.txt              Pinned: Appium-Python-Client 4.5.1, selenium 4.52.0, pytest 9.2.0
pytest.ini                    JUnit output to results/junit.xml
tests/test_mobile_web.py      Opens Chrome on a device, loads a page, checks the title
tests/test_mobile_app.py      Launches an Apps Repository app on a device, checks a live Android UI hierarchy comes back
config/kobiton.env.example    Env vars for a local run
docs/                         Setup, Standalone configuration, troubleshooting
```

## Quick start

1. Read `docs/direct-appium-setup.md` (10 minutes) or `docs/jenkins-plugin-setup.md` (15 minutes).
2. Create one Jenkins credential, ID `kobiton-api`: username = Kobiton username, password = Kobiton API key.
3. Create a Pipeline job pointing at this repo and the Jenkinsfile you want.
4. Run Build Now once so Jenkins picks up the parameters. That first build runs with the cloud defaults and fails; ignore it.
5. Build with Parameters. Set the device and, for Standalone, the server URLs (`docs/standalone-configuration.md`).
6. Check the Jenkins console for `Kobiton session id: <n>` and open that session in the Kobiton portal.

## Run locally (no Jenkins)

```bash
cp config/kobiton.env.example .env   # fill in values
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
set -a; source .env; set +a
.venv/bin/pytest tests/test_mobile_web.py
```

## Requirements

- Jenkins with Pipeline, Git, Credentials Binding and JUnit plugins. Validated on 2.580.2
- For the plugin pipeline: `kobiton-integration` plugin 41.v8c170177e47d, which needs Jenkins 2.387.3 or later
- A Linux or macOS Jenkins agent (the pipelines use `sh`) with Python 3.10+ and the `venv` module (Debian/Ubuntu: `apt install python3-venv`). Validated on a macOS agent that was also the controller
- Network access from the agent to the Kobiton Appium endpoint and to a pip index (or a local wheelhouse, see `docs/standalone-configuration.md`)
- A Kobiton user with an API key and access to at least one Android device
- Dependencies are pinned to the validated combination. Appium-Python-Client 4.5.x documents selenium 4.26 to 4.31; selenium 4.52.0 was validated here against Kobiton and works
- The tests use Kobiton's default Appium runtime with `appium:`-prefixed capabilities. If your environment is set to Basic Appium 2, follow the Kobiton guide for the `kobiton:` prefix and `automationName` changes
