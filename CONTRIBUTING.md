# Contributing

Contributions, bug reports, wiring notes for compatible ceiling fan remotes, and
documentation improvements are welcome.

## Before Opening a Pull Request

1. **Never commit secrets or personal data**:
   - Do not include Wi-Fi SSIDs/passwords, API/OTA keys, static IPs, MAC
     addresses, IRKs, personal names, or absolute local filesystem paths.
   - Always use `!secret` references in ESPHome/Home Assistant YAML.
2. **Keep raw captures readable**:
   - If adding raw RF timings for another remote model, clean them with
     `python3 tools/clean_raw.py` and confirm alternating `+`/`-` durations.
3. **Run local checks**:
   - YAML lint: `yamllint .`
   - ESPHome validation (create a local, uncommitted `esphome/secrets.yaml`
     first with dummy `wifi_ssid`, `wifi_password`, `static_ip`, `gateway`,
     and `subnet` keys):
     `esphome config esphome/fan-remote.yaml`
   - Tool tests: `pytest tools`
4. **Follow commit conventions**:
   - Use small conventional commits (`feat:`, `fix:`, `docs:`, `chore:`,
     `test:`).

## Licensing

By contributing, you agree that software/code contributions are licensed under
the [MIT License](LICENSE) and hardware/documentation contributions are
licensed under [CC BY-SA 4.0](LICENSE-HARDWARE.md).
