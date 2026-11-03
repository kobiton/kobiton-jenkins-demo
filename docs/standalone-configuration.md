# Kobiton Standalone (on-prem) configuration

The pipelines default to Kobiton cloud. For a Standalone environment, change the URLs below. All are job parameters, so no code changes are needed.

| Parameter | Cloud value | Standalone value |
|---|---|---|
| `KOBITON_SERVER_URL` (Appium endpoint, both pipelines) | `https://api.kobiton.com/wd/hub` | `https://<your-kobiton-api-host>/wd/hub` |
| `KOBITON_STANDALONE_URL` (plugin API base, plugin pipeline only) | blank (= `https://api.kobiton.com/v1`) | `https://<your-kobiton-api-host>/v1`, no trailing slash |

Get the API hostname for your environment from your Kobiton admin; it is usually not the portal hostname.

**Plugin upload on Standalone is not yet validated.** The plugin appends `/apps` and `/apps/uploadUrl` to the base URL above. That matches cloud. Whether it matches the routes on your Standalone installation has not been confirmed by Kobiton, and Kobiton has an open internal ticket where it failed. Run the plugin pipeline with `UPLOAD_NEW_VERSION = false` on Standalone until Kobiton confirms it. The direct pipeline is not affected.

Point at a lower environment (UAT or similar) first, not production.

## Checklist for the Jenkins agent (both pipelines)

The agent that runs the job needs:

- Linux or macOS with Python 3.10+ and the `venv` module (Debian/Ubuntu: `apt install python3-venv`)
- Outbound HTTPS to the Kobiton API host. If the agent has `HTTPS_PROXY` set and Kobiton is internal, add the Kobiton host to `NO_PROXY`
- If the Kobiton host uses an internal certificate authority: `REQUESTS_CA_BUNDLE=/path/to/ca.pem` for the pytest step. Set it on that step only, or use a bundle that also has the public roots your pip index uses, otherwise `pip install` fails TLS
- Access to a pip index. If there is none, one of:
  - a local wheelhouse: `PIP_NO_INDEX=1 PIP_FIND_LINKS=/path/to/wheels` on the pip step, with the three pinned packages and their dependencies in it, or
  - a prepared Python environment: set `PYTHON` to its interpreter, delete the `venv` and `pip install` lines from the Jenkinsfile, and change the pytest line to `"${PYTHON}" -m pytest ...`
- If this repo is in a private Git server, an SCM credential on the job (the Kobiton credential does not authenticate Git)

## Checklist for the Jenkins controller (plugin pipeline only)

The plugin's REST calls run on the controller, not the agent, so the controller also needs:

- HTTPS from the controller JVM to the Kobiton API host, and to the upload storage URL the API returns
- If a proxy is required: `-Dhttps.proxyHost` and `-Dhttps.proxyPort` on the controller JVM (and `-Dhttp.nonProxyHosts` for internal hosts). The plugin does not read `HTTPS_PROXY`
- If the Kobiton host uses an internal CA: import it into the controller JVM truststore (`keytool -importcert -keystore <jre>/lib/security/cacerts ...`)
- The APK on a path the controller can read (see `jenkins-plugin-setup.md`)

## Quick connectivity test from the agent

```bash
curl -s -u "<username>:<apikey>" https://<your-kobiton-api-host>/v1/devices | head -c 300
```

A JSON list of devices means credentials and agent network are fine for the REST API. A 401 means the API key is wrong. A timeout or TLS error means proxy or certificate. This checks REST from the agent only; it does not prove the Appium endpoint, the controller's path, or the upload step.

## Device selection on Standalone

Use `KOBITON_DEVICE_GROUP = ORGANIZATION` (your own devices). `KOBITON` (public cloud devices) does not apply to a Standalone environment. Set `KOBITON_PLATFORM_VERSION` to a version you have. The web test loads `SMOKE_URL` on the device; if your devices cannot reach the public internet, set `SMOKE_URL` and `SMOKE_TITLE` to an internal page.
