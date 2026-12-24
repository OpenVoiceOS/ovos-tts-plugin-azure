# Voices and audio

<!-- agent-hint
covers: voice selection, language, SSML, audio format and audio cache
source: ovos_tts_plugin_azure/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: azure-requests.md
-->

This page tells you how to select the voice, what audio the plugin makes and how the audio cache operates.

## Select a voice

Set the `voice` key in the `ovos-tts-plugin-azure` block of `mycroft.conf`. The default is `en-US-JennyNeural`. The [Azure list of voices](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/language-support?tabs=tts#text-to-speech-voices) gives the voice names.

## Language

The plugin does not select a voice from the `lang` setting of OpenVoiceOS. The configured voice speaks every sentence. For another language, set `voice` to an Azure voice of that language.

The plugin declares no language list: `available_languages` returns an empty set.

## SSML

The plugin does not support SSML. When OpenVoiceOS speaks, `ovos-plugin-manager` removes the SSML tags before synthesis. `get_tts` puts its input into the request as plain text.

## Fixed values

No configuration key changes these values.

| Value | Setting |
| :--- | :--- |
| Audio format that the plugin requests from Azure | `riff-24khz-16bit-mono-pcm` |
| File type | `wav` |
| `xml:lang` of the `speak` element | `en-us` |
| `xml:lang` of the `voice` element | `en-US` |

The two `xml:lang` values are the same for every voice.

## Audio cache

`ovos-plugin-manager` keeps the audio of each sentence and uses it again for the same sentence. The `enable_cache` key controls this, and its default is `true`.

The cache does not separate voices. After you change `voice`, a sentence that OpenVoiceOS spoke before the change can keep the old voice. Restart OpenVoiceOS after the change.

With `persist_cache` set to `true`, stored audio stays after a restart. Delete those files when you change the voice. They are in the `preloaded_cache` folder. When that key is not set, they are in the `ovos-tts-plugin-azure/default/<lang>` folder of the OpenVoiceOS cache directory.

---
[Home](index.md) · [Next →](azure-requests.md)
