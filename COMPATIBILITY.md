# Compatibility evidence

Drobo Insights is intended for network-attached Drobo devices that expose a compatible read-only NASD status stream. A model name or open port alone does not demonstrate compatibility.

| Model | Status | Evidence |
| --- | --- | --- |
| Drobo 5N | Hardware validated | Firmware 4.3.1-8.126.117497; Home Assistant 2026.12.2; setup and all 15 entities confirmed. Disconnect/recovery remains unverified on physical hardware. |
| Drobo 5N2 | Candidate, unverified | NASD exists on this model; packet and slot semantics must be checked. |
| Drobo FS | Unverified | Status packet and slot mapping needed. |
| DroboPro FS | Unverified | Status packet and slot mapping needed. |
| Drobo B800fs | Unverified | Status packet and slot mapping needed. |
| Drobo B810n | Unverified | Status packet and slot mapping needed. |
| USB/Thunderbolt direct-attached devices | Outside current scope | No direct-attached transport implemented. |

The parser reads the model, serial and slot list dynamically. Nevertheless, schema, raw health codes, slot numbering, cache-slot identity, capacity semantics and firmware variations must be independently checked. The sixth slot is recognized as mSATA only for the validated 5N model. Other models must not be assigned that mapping without evidence.

## Evidence levels

- **Unverified:** no validated sample.
- **Candidate:** protocol evidence exists, but the integration is not yet validated against the model.
- **Fixture validated:** anonymized model/firmware sample passes parser and expected entity mapping tests, without claiming live compatibility.
- **Hardware validated:** reported live configuration, capacity and slot comparisons against Drobo Dashboard for a specified model/firmware.
- **Lifecycle validated:** additionally, controlled disconnect/reconnect, restart/reload and entity-identity tests pass on hardware.

Record model, firmware, HA version, integration version, date, evidence and outstanding limitations. Never infer support from model similarity.

## Contributing samples

Use the compatibility report issue template. Include only read-only status data. Replace all device/disk serials with consistent synthetic IDs; remove hostnames, IP/MAC addresses, share names, usernames and other identifying data. Do not submit authentication material, raw logs containing secrets, or private network configurations. Preserve XML structure, slot numbers, raw statuses, and capacity values necessary to validate semantics. Never run destructive drive removal, power-loss or firmware-change experiments to collect evidence.
