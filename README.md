# Drobo Insights

[![Open in Home Assistant Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=racf1968&repository=ha-drobo-insights&category=integration)

![Drobo Insights icon](custom_components/drobo_insights/brand/icon.png)

An unofficial, local, read-only Home Assistant integration for Drobo NAS devices using NASD. No cloud service, Drobo Dashboard, intermediary server, or account required.

## Compatibility

Initial release tested on a Drobo 5N running firmware 4.3.1-8.126.117497 and Home Assistant Core 2026.12.2. Other models and firmware are not yet validated. Minimum Home Assistant version is conservatively set to the tested release.

## Installation

### Home Assistant Marketplace

Home Assistant 2026.11 introduced the built-in Marketplace,
formerly known as HACS.

1. Open **Settings > Marketplace**.
2. Select **Add from link**.
3. Enter `https://github.com/racf1968/ha-drobo-insights`.
4. Select **Integration** if prompted and install Drobo Insights.
5. Restart Home Assistant if requested.
6. Open **Settings > Devices & services > Add integration > Drobo Insights**.
7. Enter your Drobo hostname or IP address and TCP port (default: 5000).

### Manual

Copy the `custom_components/drobo_insights` directory to the Home Assistant configuration directory under `custom_components`. Restart Home Assistant and add the integration as above.

Existing manual installations can be managed by the Marketplace once installed from the same domain. Back up the configuration before changing installation method. Do not delete the configuration entry merely to switch installation methods.

## Entities

- Connectivity (binary sensor)
- Health (reported NASD status, not a complete disk integrity assessment)
- Protected, used and free capacity (native unit: bytes; configurable display units in Home Assistant)
- Storage utilization (%)
- Installed disk count
- Relayout remaining (raw value)
- Firmware
- One sensor per reported slot, including the Drobo 5N's mSATA slot

Slot attributes include raw status, capacity, model, firmware, serial and reported error count. Disk temperatures and SSD wear are omitted because they have not been validated. Unknown status codes are not treated as healthy.

## Operation and limitations

The integration opens a local TCP connection to port 5000 and receives one bounded NASD XML status message every 60 seconds. It does not transmit commands or modify device settings. The configured serial is verified before updates. Network and parsing failures make entities unavailable; live recovery after disconnection has not yet been tested. Do not expose NASD to the internet. This integration does not verify backups, implement SMART testing, or replace the Drobo's administration tools. Redact serial numbers, names, network addresses and other identifying data before sharing logs.

The NASD protocol is based on the community documentation at [DroboPorts](https://github.com/droboports/droboports.github.io/wiki/NASD-XML-format). Drobo is a third-party trademark; this project is not affiliated with the manufacturer or Home Assistant.

## Development

Run the protocol tests with:

```sh
python -m unittest discover -s tests -v
```

The protocol client is self-contained and has no additional Python dependencies. The HACS and Hassfest workflows validate the repository on GitHub.

## Model compatibility and quality gates

See [COMPATIBILITY.md](COMPATIBILITY.md) for model-specific evidence and limitations, and [TESTING.md](TESTING.md) for our test strategy and release criteria. Reports for additional hardware are welcome through the compatibility report issue template. Candidate models are not advertised as supported until evidence is available.
