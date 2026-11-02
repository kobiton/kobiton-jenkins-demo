# Kobiton + Jenkins demo

Two small Jenkins pipelines that run an Appium test on a real Kobiton device. Same test framework (Python + pytest + Appium Python Client), two ways to connect Jenkins to Kobiton:

| Pipeline | File | What it shows |
|---|---|---|
| Direct | `Jenkinsfile.direct` | No Kobiton plugin. Jenkins Credentials hold the Kobiton login, pytest talks to the Kobiton Appium endpoint. Runs a mobile web test (Chrome on a real Android device). |
| Plugin | `Jenkinsfile.plugin` | Uses the official `kobiton-integration` Jenkins plugin to inject credentials and, optionally, upload an app build to the Kobiton Apps Repository. Runs a native app test on that app. |

Both publish JUnit results to Jenkins and leave the session (video, logs, screenshots) in the Kobiton portal.

## What the plugin does and does not do

The Kobiton Jenkins plugin gives you two things:

1. A build wrapper that holds the Kobiton username and API key (and a Standalone URL for on-prem).
2. A build step that uploads an app file to the Apps Repository and sets `KOBITON_APP_ID` for later steps.

It does not run tests. Test execution is identical with or without it. Use the plugin if you want Jenkins to push each build into Kobiton's Apps Repository; otherwise the direct approach is simpler.

## Repo layout

```
Jenkinsfile.direct            Pipeline without the plugin
Jenkinsfile.plugin            Pipeline with the plugin
requirements.txt              Appium-Python-Client, selenium, pytest
pytest.ini                    JUnit output to results/junit.xml
tests/test_mobile_web.py      Opens Chrome on a device, loads a page, checks the title
tests/test_mobile_app.py      Launches an Apps Repository app on a device, checks the UI loaded
config/kobiton.env.example    Env vars for a local run
docs/                         Setup, Standalone configuration, troubleshooting
```

## Quick start

1. Read `docs/direct-appium-setup.md` (10 minutes) or `docs/jenkins-plugin-setup.md` (15 minutes).
2. Create one Jenkins credential, ID `kobiton-api`: username = Kobiton username, password = Kobiton API key.
3. Create a Pipeline job pointing at this repo and the Jenkinsfile you want.
4. Build with Parameters. Set the device and, for Standalone, the server URLs (`docs/standalone-configuration.md`).
5. Check the Jenkins console for `Kobiton session id: <n>` and open that session in the Kobiton portal.

## Run locally (no Jenkins)

```bash
cp config/kobiton.env.example .env   # fill in values
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
set -a; source .env; set +a
.venv/bin/pytest tests/test_mobile_web.py
```

## Requirements

- Jenkins 2.387.3 or later (validated on 2.580.2) with Pipeline, Git, Credentials Binding and JUnit plugins
- Jenkins agent with Python 3.9+ and network access to the Kobiton endpoint
- For the plugin pipeline: `kobiton-integration` plugin (validated on 41.v8c170177e47d)
- A Kobiton user with an API key and access to at least one Android device
