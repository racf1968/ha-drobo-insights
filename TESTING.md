# Testing and release gates

No green check is assumed. CI must pass without ignored HACS or Hassfest failures before a public release. Compatibility claims require evidence recorded in COMPATIBILITY.md.

## Layers

1. Protocol/unit tests: standard-library tests against synthetic XML and a local TCP server. Validate fragmentation, bounds, malformed payloads, identity, capacity, and read-only behavior.
2. Home Assistant integration tests: real HA runtime and config entry/entity registry with the NASD client mocked. Validate setup, entities, failure/recovery, duplicate config and unload/reload. These do not establish real-device compatibility.
3. Hardware checks: compare status, physical bay mapping, native disk attributes and protected/used/free capacity against the manufacturer's interface; verify refresh and recovery with a safe controlled network outage, not a disk removal or power interruption. Never infer SMART health or backup success from a healthy NASD report.
4. Distribution checks: HACS, Hassfest, installation from the official release and upgrade without losing entity identities.

## Running tests

Protocol suite (Python 3.12+):
```bash
python -m unittest discover -s tests -p 'test_api.py' -v
```

HA runtime suite (Python >=3.14.2, matching HA 2026.12.2):
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-test.txt
python -m pytest tests/integration -v
```

For changes in protocol interpretation, include anonymized fixtures and regression tests. Tests should assert both correct output and safe behavior when data is missing, malformed or stale. Do not silently map unknown states to healthy or a cache device to a data disk.

## Release checklist

- [ ] All protocol and Home Assistant integration tests green.
- [ ] HACS and Hassfest green; no ignored failures.
- [ ] Document new or changed status mappings and compatibility evidence.
- [ ] Confirm config entry lifecycle and entity IDs remain stable.
- [ ] Hardware smoke test on a previously validated model.
- [ ] Release notes describe known issues and limitations.
- [ ] Install or upgrade through the Marketplace and verify rendering and recovery.

Current baseline: thirteen protocol tests passed before publication; real 5N setup and 15 entity states verified. The HA runtime suite, protocol tests, HACS validation and Hassfest passed in GitHub Actions.
