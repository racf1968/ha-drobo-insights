# Changelog

## 0.1.1

- Updated installation instructions for Home Assistant Marketplace.
- Added direct Marketplace installation badge.
- Updated publication and testing documentation.
- Recorded successful CI validation and HA integration tests.
- No changes to runtime behavior, entities or NASD protocol.

## 0.1.0

- Initial read-only NASD integration for Home Assistant.
- Device setup via hostname/IP and port; no credentials or additional packages.
- Device connectivity, status, capacity, utilization, firmware and slot sensors.
- Bounded asynchronous status polling every 60 seconds.
- Tested on Drobo 5N firmware 4.3.1-8.126.117497, Home Assistant Core 2026.12.2.
- HACS metadata, original brand icon and validation workflow for public distribution.

### Drobo 5N firmware compatibility note

The tested firmware, **4.3.1-8.126.117497** (May 2022), is the latest official Drobo 5N release documented in the manufacturer's [release notes](https://files.drobo.com/webrelease/5N/Release-Notes-firmware-5N-4.3.1.pdf) that we could identify. This is a historical reference, not a guarantee of stability or a live update check.

The [DroboApps community archive](https://github.com/dhomas1/DroboApps#drobo-5n) reports that firmware versions 4.3.0 and 4.3.1 were withdrawn after user-reported issues, and identifies 4.2.1 as the last known-good version. We have not independently confirmed the withdrawal or its underlying issues with the manufacturer.

Drobo Insights 0.1.0 was successfully tested against a real 5N on 4.3.1; compatibility with 4.2.1 and other firmware versions remains unverified. The integration only reads NASD telemetry and neither requires nor recommends a firmware upgrade or downgrade.

### Project quality gates

- Added model compatibility evidence levels, a hardware report issue form, and a release checklist.
- Added regression coverage for invalid capacities, duplicate slots, dynamic model/slot parsing, and no transmitted commands.
- Added a Home Assistant runtime test suite for configuration, entity registration, failure/recovery, serial identity checks, and reload; pending initial CI execution.
