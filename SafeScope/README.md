# SafeScope

SafeScope is a Windows desktop tool for **defensive security review** of code folders/files and web pages you own or have explicit permission to test. It generates a Markdown report with key findings, severity, evidence, defensive verification steps, and remediation guidance.

## Key properties

- **Simple desktop UI**: enter a URL or local path, provide an analysis endpoint/key/model, and run a scan.
- **Ownership attestation required**: scans are blocked until the user fills in a clear ownership/permission statement.
- **Defensive-only boundaries**: prompts and output filters are designed to reject exploit/payload/bypass-style content and keep reproduction steps defensive.
- **Local encrypted settings**: optional API key storage uses a locally generated key in `data/config/` inside the app folder.
- **App-local storage**: reports/config/runtime deps are stored inside the application root (`data/`, `runtime/`).
- **Language & theme**: EN / RU / 中文, light/dark theme.
- **Built-in instructions**: available from the UI.

## Project structure

```text
SafeScope/
  app/
    main.py         # Tkinter UI
    i18n.py         # EN/RU/ZH strings
    scanner.py      # Target collection (URL/folder/file) + redaction
    analyzer.py     # Endpoint request + JSON parsing
    policy.py       # Defensive guardrails/sanitization
    prompts.py      # Defensive audit prompt
    report.py       # Markdown report generation
    secure_store.py # Local encrypted config
    config.py       # Defaults and app-local paths
  assets/
    safescope.ico
  launcher.py       # Installs deps into runtime/deps and launches app
  uninstall.py      # Removes app data/runtime created by SafeScope
  data/             # Created at runtime: config + reports
  runtime/          # Created at runtime: deps/cache/tmp/logs
  requirements.txt
  build_exe.bat
```

## Quick start (development)

1. Install Python 3.10+.
2. Install dependencies:

```bat
pip install -r requirements.txt
```

3. Run:

```bat
python -m app.main
```

## Build EXE files

```bat
build_exe.bat
```

Build outputs in `dist\` (and copies `SafeScope.exe`, `SafeScope-Launcher.exe`, `uninstall.exe` to project root for convenience):

- `SafeScope.exe` - main standalone app (windowed, uses app icon)
- `SafeScope-Launcher.exe` - installs dependencies into `runtime\deps` inside app folder when needed; launches `SafeScope.exe` if present
- `uninstall.exe` - removes `data/`, `runtime/`, and legacy SafeScope folders inside the app folder
- `requirements.txt` - used by launcher for dependency installation

The build script applies `assets/safescope.ico` as the EXE icon and bundles it for the window icon at runtime.

## GitHub publishing note

This repository includes built Windows executables in the project root for convenience: `SafeScope.exe`, `SafeScope-Launcher.exe`, and `uninstall.exe`. You can also attach them to GitHub Releases when publishing a version.

## Analysis endpoint configuration

SafeScope expects a chat-completions compatible endpoint (URL ending with `/chat/completions`).

- **Endpoint**: e.g. `https://openrouter.ai/api/v1/chat/completions`
- **API key**: your provider key
- **Model**: model name supported by your endpoint

Default example in app: `qwen/qwen-2.5-7b-instruct:free` via OpenRouter (free tier; availability/limits vary by region/provider). You can replace it with any compatible provider available in your region.

## Safety boundaries

- Use only on targets you own or have explicit written permission to test.
- The tool includes defensive guardrails, but no automated filter is perfect. Review outputs before acting.
- Reports are for defensive remediation guidance, not certification or proof of absence of vulnerabilities.
- Do not use this tool for unauthorized testing, exploitation, or bypassing security controls.
- The ownership attestation and filters are technical safeguards, not legal protection.

## Credits

- Icon artwork/authorship: **null studio**
- Build/package credit: **opco**

## Disclaimer

Provided as-is for defensive security review. Users are responsible for complying with applicable laws, contracts, and authorization requirements.
