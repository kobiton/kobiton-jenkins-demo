# Kobiton Standalone (on-prem) configuration

The pipelines default to Kobiton cloud. For a Standalone environment, change two URLs. Both are job parameters, so no code changes are needed.

| Parameter | Cloud value | Standalone value |
|---|---|---|
| `KOBITON_SERVER_URL` (Appium endpoint, both pipelines) | `https://api.kobiton.com/wd/hub` | `https://<your-kobiton-api-host>/wd/hub` |
| `KOBITON_STANDALONE_URL` (plugin API base, plugin pipeline only) | blank | `https://<your-kobiton-api-host>/v1` |

Get the exact API hostname for your environment from your Kobiton admin or Kobiton support; it is usually not the same hostname as the portal. Confirm the `/v1` suffix for the plugin field with Kobiton before relying on it.

Point at a lower environment (UAT or similar) first, not production.

## Checklist for the Jenkins agent

The agent that runs the job needs:

- Python 3.9+ and `pip` (or a Python tool installation configured in Jenkins)
- Outbound HTTPS to the Kobiton API host, through your proxy if there is one. Set `HTTPS_PROXY` in the job or agent environment if required
- If your Kobiton Standalone uses an internal certificate authority, the agent's Python must trust it: set `REQUESTS_CA_BUNDLE=/path/to/ca.pem` (and `SSL_CERT_FILE` for the plugin's Java side, add the CA to the Jenkins JVM truststore)
- Permission to create a virtualenv in the workspace (or pre-install the three packages in `requirements.txt` and remove the venv lines from the Jenkinsfile)

## Quick connectivity test from the agent

```bash
curl -s -u "<username>:<apikey>" https://<your-kobiton-api-host>/v1/devices | head -c 300
```

A JSON list of devices means credentials and network are fine. A 401 means the API key is wrong. A timeout or TLS error means proxy or certificate.

## Device selection on Standalone

Use `KOBITON_DEVICE_GROUP = ORGANIZATION` (your own devices). `KOBITON` (public cloud devices) does not apply to a Standalone environment. `KOBITON_DEVICE_NAME` accepts wildcards; `*` takes any available Android device.
