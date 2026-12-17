"""Home Assistant integration tests; mock the external NASD endpoint only."""
from dataclasses import replace
from unittest.mock import AsyncMock

import pytest
from homeassistant.config_entries import SOURCE_USER
from homeassistant.const import CONF_HOST, CONF_PORT, STATE_OFF, STATE_ON, STATE_UNAVAILABLE
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant.common import MockConfigEntry

from custom_components.drobo_insights.api import DroboError, parse_status
from custom_components.drobo_insights.const import DOMAIN

# Reuse the same synthetic XML fixture as the isolated parser tests.
from test_api import sample

HOST = "drobo.example.test"
DATA = {CONF_HOST: HOST, CONF_PORT: 5000}


@pytest.fixture
def snapshot():
    return parse_status(sample())


@pytest.fixture
def client(monkeypatch, snapshot):
    mock = AsyncMock(return_value=snapshot)
    monkeypatch.setattr("custom_components.drobo_insights.config_flow.async_get_status", mock)
    monkeypatch.setattr("custom_components.drobo_insights.coordinator.async_get_status", mock)
    return mock


def entity_id(hass, platform, serial, key):
    registry = er.async_get(hass)
    result = registry.async_get_entity_id(platform, DOMAIN, f"{serial}_{key}")
    assert result is not None
    return result


async def setup_entry(hass, snapshot):
    entry = MockConfigEntry(domain=DOMAIN, title=snapshot.name, unique_id=snapshot.serial, data=DATA)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def test_config_flow_and_duplicate(hass, snapshot, client):
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(result["flow_id"], DATA)
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["data"] == DATA
    await hass.async_block_till_done()
    duplicate = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER}, data=DATA)
    assert duplicate["type"] is FlowResultType.ABORT
    assert duplicate["reason"] == "already_configured"


async def test_config_flow_failure(hass, client):
    client.side_effect = DroboError("test connection failure")
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER}, data=DATA)
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "cannot_connect"}


async def test_entities_and_physical_slots(hass, snapshot, client):
    entry = await setup_entry(hass, snapshot)
    registry = er.async_get(hass)
    assert len(er.async_entries_for_config_entry(registry, entry.entry_id)) == 15
    def state(key):
        return hass.states.get(entity_id(hass, "sensor", snapshot.serial, key))
    assert state("health").state == "healthy"
    assert state("disks").state == "3"
    assert float(state("utilization").state) == 0.89
    assert float(state("total").state) == snapshot.total
    assert float(state("used").state) == snapshot.used
    assert float(state("free").state) == snapshot.free
    assert state("slot_0").state == "online"
    assert state("slot_0").attributes["capacity_bytes"] == 4000787030016
    assert state("slot_1").state == "empty"
    assert state("slot_5").state == "empty"
    assert hass.states.get(entity_id(hass, "binary_sensor", snapshot.serial, "connectivity")).state == STATE_ON


async def test_failure_recovery_and_serial_guard(hass, snapshot, client):
    entry = await setup_entry(hass, snapshot)
    coordinator = entry.runtime_data
    health = entity_id(hass, "sensor", snapshot.serial, "health")
    connected = entity_id(hass, "binary_sensor", snapshot.serial, "connectivity")
    client.side_effect = DroboError("test outage")
    await coordinator.async_refresh()
    await hass.async_block_till_done()
    assert hass.states.get(health).state == STATE_UNAVAILABLE
    assert hass.states.get(connected).state == STATE_OFF
    client.side_effect = None
    client.return_value = replace(snapshot, serial="different_device")
    await coordinator.async_refresh()
    await hass.async_block_till_done()
    assert hass.states.get(health).state == STATE_UNAVAILABLE
    client.return_value = snapshot
    await coordinator.async_refresh()
    await hass.async_block_till_done()
    assert hass.states.get(health).state == "healthy"
    assert hass.states.get(connected).state == STATE_ON


async def test_reload_preserves_entity_identity(hass, snapshot, client):
    entry = await setup_entry(hass, snapshot)
    registry = er.async_get(hass)
    before = {e.unique_id: e.entity_id for e in er.async_entries_for_config_entry(registry, entry.entry_id)}
    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    after = {e.unique_id: e.entity_id for e in er.async_entries_for_config_entry(registry, entry.entry_id)}
    assert before == after
    assert len(after) == 15
