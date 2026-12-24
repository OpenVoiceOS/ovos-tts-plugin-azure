# Azure requests and errors

<!-- agent-hint
covers: the two requests to Azure, the access token and the failure behaviour
source: ovos_tts_plugin_azure/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: voices.md
-->

This page tells you what the plugin sends to Azure and what happens when a request fails.

## Requests

The plugin sends two types of `POST` request. `<region>` is the value of the `region` key.

| Request | URL | Headers |
| :--- | :--- | :--- |
| Access token | `https://<region>.api.cognitive.microsoft.com/sts/v1.0/issueToken` | `Ocp-Apim-Subscription-Key` |
| Speech | `https://<region>.tts.speech.microsoft.com/cognitiveservices/v1` | `Authorization`, `Content-Type`, `X-Microsoft-OutputFormat`, `User-Agent` |

The body of the speech request is an SSML document with the voice name and the sentence. A sentence that comes from the [audio cache](voices.md#audio-cache) makes no speech request.

## Access token

The plugin asks for a token when OpenVoiceOS loads it. It uses that token for 9 minutes. The first synthesis after that time asks for a new token.

The plugin does not check the reply to the token request. This has two effects:

- A wrong key does not stop the load. The first synthesis fails.
- The plugin keeps the reply of a failed token request for 9 minutes. To ask again before that time ends, restart OpenVoiceOS.

## Errors

| Condition | Result |
| :--- | :--- |
| No network connection when OpenVoiceOS starts | The plugin does not load. OpenVoiceOS does not speak, and `ovos-audio` does not use the fallback engine. Restore the connection, then restart OpenVoiceOS. |
| The speech request gets a status other than 200 | The log shows `Status code: <code> Error. Reason: <reason>`. `get_tts` returns `None`. |
| No network connection during a synthesis | `get_tts` raises a `requests` exception. |

When OpenVoiceOS speaks and `get_tts` returns `None`, the synthesis raises an error. After a failed synthesis, `ovos-audio` uses the engine in `tts.fallback_module`. The default value is empty, which gives no fallback.

The plugin sets no timeout on its requests.

---
[← Prev](voices.md) · [Home](index.md)
