# Claude Code Free

A lightweight OpenRouter-powered launcher and terminal dashboard for Claude Code.

Claude Code Free lets you use compatible OpenRouter models with Claude Code and monitor provider connectivity and request quota directly in your terminal.

## Features

- **OpenRouter integration** — connect Claude Code to OpenRouter using your API key.
- **Terminal dashboard** — display model information, provider connection status, context information and API request quota.
- **Pixel mascot** — a custom terminal mascot displayed alongside Claude Code.
- **Compact interface** — designed to remain readable across different terminal widths.
- **macOS Keychain integration** — retrieve the OpenRouter API key securely without hardcoding it into the launcher.
- **Graceful context handling** — display an unavailable state when Claude Code does not provide context usage statistics.

## Dashboard

The dashboard uses three primary indicators:

| Indicator | Meaning |
|---|---|
| MODEL | Currently configured model and provider connection status |
| CTX | Claude Code context-window usage |
| REQ | OpenRouter API request usage and remaining quota |

Example:

```text
MODEL  nvidia/nemotron-3.5-super-vl:free  ● Connected
CTX    n/a  waiting for context data
REQ    19/50  31 left
```

Context usage depends on the session data supplied by Claude Code. When usage statistics are unavailable, the dashboard displays `CTX n/a` rather than inventing values.

OpenRouter quota information depends on the availability of provider usage data.

## Requirements

- macOS
- Claude Code CLI
- Python 3
- An OpenRouter account
- An OpenRouter API key
- A terminal with ANSI color support

## Installation

Clone the repository:

```bash
git clone https://github.com/mykolamieshkov-web/claude-code-free.git
cd claude-code-free
```

Run the project installer:

```bash
python3 project-config/openrouter-dashboard.py
```

The installer is responsible for configuring the dashboard integration with Claude Code.

Follow the installer instructions to configure your OpenRouter API key.

## Launch

Start Claude Code through the dedicated launcher:

```bash
claude-free
```

The launcher configures the OpenRouter connection and starts the installed Claude Code CLI.

## Configuration and security

The launcher retrieves the OpenRouter API key from macOS Keychain.

The Keychain service name used by the current launcher is:

```text
claude-free-openrouter
```

The API key should never be committed to Git or stored in public configuration files.

Do not publish personal settings, credentials, tokens or local machine paths.

## Project structure

```text
claude-code-free/
├── project-config/
│   ├── dashboard_ui/
│   │   ├── api.py
│   │   ├── components.py
│   │   ├── installer.py
│   │   ├── mascot.py
│   │   ├── render.py
│   │   ├── theme.py
│   │   └── utils.py
│   ├── openrouter-dashboard.py
│   ├── openrouter-statusline.sh
│   └── settings.json
├── README.md
├── CONTRIBUTING.md
└── HANDOFF.md
```

The structure above describes the intended standalone repository layout. Additional documentation, assets and project files may be included.

## Current limitations

- Claude Code may not expose context usage statistics for every model or session.
- OpenRouter quota information depends on the provider usage endpoint and available account data.
- The current intermediate release targets macOS Terminal. VS Code Integrated Terminal compatibility still requires independent verification.
- Compatibility with other operating systems has not been established.

## Development

Contributions and improvements are welcome.

Please read [CONTRIBUTING.md](CONTRIBUTING.md) before submitting changes.

Keep changes focused, preserve existing user configuration and never commit credentials.

## License

MIT License

Copyright (c) 2026 Mykola Mieshkov

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.