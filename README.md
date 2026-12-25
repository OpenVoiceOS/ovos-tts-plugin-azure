# ovos-tts-plugin-azure

<!-- agent-hint
covers: install, configuration and one Python example of the Azure text-to-speech plugin
source: ovos_tts_plugin_azure/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) text-to-speech plugin synthesizes speech with the speech service of Microsoft Azure. It saves the audio as a WAV file.

You need these items:

- A Microsoft Azure subscription with a [Speech resource](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/get-started-text-to-speech?pivots=programming-language-rest). The "Prerequisites" section of that page tells you how to create one. Azure sets its price and its quota.
- The key and the region of that resource.
- An internet connection. The plugin sends the text that it synthesizes to Azure.

## Install

```bash
uv pip install --prerelease=allow ovos-tts-plugin-azure
```

Every release of this package on PyPI is a prerelease. The option `--prerelease=allow` lets uv install prereleases of the package and of its dependencies. Run the command in the environment that runs OpenVoiceOS. Then restart OpenVoiceOS.

The package requires `ovos-plugin-manager>=2.1.0,<3.0.0`. It cannot share an environment with version 3 of `ovos-plugin-manager`.

## Configuration

Add this to `mycroft.conf`:

```json
{
  "tts": {
    "module": "ovos-tts-plugin-azure",
    "ovos-tts-plugin-azure": {
      "api_key": "<your Azure Speech key>",
      "region": "westus"
    }
  }
}
```

| Key | Default | Effect |
| :--- | :--- | :--- |
| `api_key` | none | The key of your Speech resource. It is necessary. |
| `region` | `westus` | The region of your Speech resource. It is part of the Azure address. |
| `voice` | `en-US-JennyNeural` | The name of the Azure voice. The plugin does not select a voice from the `lang` setting. |

The key is a secret. Do not put it in a file that you share.

## Example

This Python code writes `hello.wav`. It needs a valid key and a network connection.

```python
from ovos_tts_plugin_azure import AzureTTSPlugin

tts = AzureTTSPlugin(config={"api_key": "<your Azure Speech key>", "region": "westus"})
tts.get_tts("Hello world", "hello.wav")
```

On success, `get_tts` returns the pair `(wav_file, None)`. The second item is for phonemes, and the plugin makes none. [Azure requests and errors](docs/azure-requests.md) tells you what happens on a failure.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Voices and audio](docs/voices.md) | how to select a voice, the audio format, SSML and the audio cache |
| [Azure requests and errors](docs/azure-requests.md) | what goes to Azure and what happens when a request fails |
| [OVOS technical manual: TTS plugins reference](https://openvoiceos.github.io/beta-technical-manual/tts-plugins-reference/) | this plugin next to the other TTS plugins of OpenVoiceOS |

## Credits

`pyproject.toml` names Gwendal Roulleau as the author. The source file has an Apache-2.0 header with the copyright of Mycroft AI Inc.

## License

Apache-2.0. See [LICENSE.txt](LICENSE.txt).
