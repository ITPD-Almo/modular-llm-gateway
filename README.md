# Modular LLM Gateway

Put a configurable layer between a chat client and an LLM provider. The gateway runs an ordered list of Python plugins before and after each provider call, then returns the reply, the plugin trace, and a request ID you can use to find diagnostic events. Try it locally with the built-in fake provider or connect your own DeepSeek account.

## Install and try

On Linux or macOS, download and run the installer. It needs a shell, `curl`, `tar`, and an internet connection for the initial download. It installs its own Python runtime and doesn't need Git or Docker. See [supported systems](docs/terminal.md#supported-targets-and-requirements).

```sh
curl -fsSL https://raw.githubusercontent.com/ITPD-Almo/modular-llm-gateway/v0.9.0/install.sh -o llmgw-install.sh &&
  sh llmgw-install.sh --ref v0.9.0 &&
  export PATH="$HOME/.local/bin:$PATH"
```

This command installs the source from [release v0.9.0](https://github.com/ITPD-Almo/modular-llm-gateway/releases/tag/v0.9.0). The launcher reports `llmgw 0.7.0`, the packaged CLI version in that release. For another build, use the same release tag or full commit in both places in the command. See the [available releases](https://github.com/ITPD-Almo/modular-llm-gateway/releases) and [installation guide](docs/terminal.md#one-line-installation).

Run the five-scenario demo with `llmgw demo`. It uses sample data and the fake provider, so it works without an API account. To send your own local test request, start the gateway in one terminal.

```sh
llmgw serve --provider fake
```

In another terminal, check health and send a chat.

```sh
export PATH="$HOME/.local/bin:$PATH"
llmgw health
llmgw chat "hello"
```

Expect a healthy status and the reply `fake: HELLO` with the `metadata` and `uppercase` plugins in the trace. Open the API documentation at `http://127.0.0.1:8000/docs` while the server is running. Stop it with Ctrl+C in the first terminal. For a source installation, follow [Setup and run](docs/setup.md).

## Configure the gateway

- **Change which plugins run.** Use `llmgw init ./gateway-plugins` to create a sample workspace. Edit its `plugins.json`, then restart with `llmgw serve --provider fake --config ./gateway-plugins/plugins.json`. The plugin list runs in file order. Follow the [plugin guide](docs/plugins.md) to add your own Python plugin.
- **Connect DeepSeek.** Run `llmgw setup`, enter your own key in the hidden prompt, and select a model. Restart with `llmgw serve` to use the saved profile. Real chat requests may use your DeepSeek balance. See [provider setup and logout](docs/terminal.md#connect-your-own-deepseek-account).
- **Deploy for other users.** Follow the [deployment runbook](docs/deployment.md) for staging, production, access controls, telemetry, and rollback. Use the private access details supplied by your deployment operator.

## Limits

The local server listens on loopback by default. It relies on an external gate for client authentication and HTTPS on a shared deployment. Load Python plugins you trust. The built-in fake provider gives deterministic responses for checks, and optional DeepSeek use needs a valid key and network access. See the [operating guide](docs/operations.md) for request limits, timeouts, and diagnostics.

Find the maintained product and operating guides in the [documentation index](docs/index.md).

## License

[MIT](LICENSE).

## Course information

Modular LLM Gateway was built by Team 9 for the IT Product Development course at Innopolis University. See the [Week 10 report](reports/week-10/README.md).
