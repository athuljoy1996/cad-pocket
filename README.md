CAD Pocket

A mobile text-to-CAD Android app in the spirit of
[Zoo Modeling App](https://github.com/KittyCAD/modeling-app),
[kittycad.py](https://github.com/KittyCAD/kittycad.py) and
[CADAM](https://github.com/Adam-CAD/CADAM) — BYOK (bring your own API key):
every user pastes their own third-party API keys, nothing is hard-coded.

Features

Provider	What it does	Key you need	
`local`	Offline parametric engine: box / cylinder / gear from numbers in your prompt	none	
`zoo`	AI text-to-CAD, downloads a real STL via Zoo's ML API	`ZOO_API_TOKEN` from zoo.dev/account/api-tokens	
`openai`	Generates OpenSCAD code	OpenAI API key	
`anthropic`	Generates OpenSCAD code	Anthropic API key	
`openrouter`	Generates OpenSCAD code with any model	OpenRouter key	
`google`	Generates OpenSCAD code (Gemini)	Google AI Studio key	

Plus:
- On-device 3D STL viewer with touch orbit / pinch zoom
- Export STL / SCAD to the Download folder
- All keys stored locally in `~/.cadpocket_keys.json`

Project layout

```
main.py              Kivy app: home / settings / 3D viewer / code viewer
providers.py         Key storage + OpenAI/Anthropic/OpenRouter/Gemini clients
zoo_client.py        Zoo (KittyCAD) Design API: ML text-to-CAD + file conversion
stl.py               ASCII/binary STL read/write + offline primitives
viewer.py            Kivy RenderContext mesh viewer
buildozer.spec       Android packaging config
.github/workflows/build-apk.yml   One-click cloud APK build
```

Build the APK

Option A — GitHub Actions (free, no local setup)

1. Push this folder to a GitHub repo.
2. Go to Actions → Build APK → Run workflow.
3. Download the `cadpocket-apk` artifact (debug APK), install on your phone.

Option B — Local Buildozer

```bash
sudo apt install python3-pip openjdk-17-jdk unzip zip
pip install --user buildozer cython
sudo apt install libncurses5  # NDK dependency on Ubuntu 22.04+

buildozer android debug          # first run downloads SDK/NDK (~30 min)
buildozer android deploy run   # install on a connected device
```

The APK lands in `bin/cadpocket-0.1-arm64-v8a_armeabi-v7a-debug.apk`.

Using the app

1. Open API key settings, paste the keys you have, tap Save keys.
2. Type a description, e.g. `A 12-tooth gear, 8 mm thick with a 6 mm bore`.
3. Pick a provider and tap Generate:
   - `zoo` → polls the ML job and opens the STL in the 3D viewer
   - LLM providers → shows editable OpenSCAD code you can export
   - `local` → works fully offline
4. Export saves the file to `Download/` on your phone.

Notes

- Zoo's API uses bearer-token auth exactly like the official `kittycad.py`
  SDK (`ZOO_API_TOKEN`); `zoo_client.py` calls the same REST endpoints with
  `urllib` so the APK stays light (no heavy SDK dependencies on Android).
- For production, switch the debug build to a signed release build and
  consider proxying LLM calls through your own backend instead of shipping
  user keys to providers directly from the device.
- This project is clean-room code inspired by the repos above; it does not
  copy GPL code from CADAM.