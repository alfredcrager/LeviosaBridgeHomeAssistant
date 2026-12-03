"""The Leviosa shades Zone integration."""

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers import service
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .aioleviosa import LeviosaZoneHub, LvsaApiError
from .const import DOMAIN, SERVICE_NEXT_DOWN_POS, SERVICE_NEXT_UP_POS

PLATFORMS = [Platform.COVER]


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """Set up the Leviosa shades Zone component."""
    service.async_register_platform_entity_service(
        hass,
        DOMAIN,
        SERVICE_NEXT_DOWN_POS,
        entity_domain=Platform.COVER,
        func="next_down_pos",
        schema={},
    )
    service.async_register_platform_entity_service(
        hass,
        DOMAIN,
        SERVICE_NEXT_UP_POS,
        entity_domain=Platform.COVER,
        func="next_up_pos",
        schema={},
    )
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Leviosa shades Zone from a config entry."""
    # Make sure the Zone is reachable before setting up the platforms.
    # ConfigEntryNotReady must be raised here (not in cover.py) so Home
    # Assistant retries the setup later with an increasing delay.
    hub = LeviosaZoneHub(
        hub_ip=entry.data[CONF_HOST],
        hub_name=entry.title,
        websession=async_get_clientsession(hass),
    )
    try:
        await hub.getHubInfo()
    except LvsaApiError as err:
        raise ConfigEntryNotReady(
            f"Unable to connect to the Leviosa Zone at {entry.data[CONF_HOST]}"
        ) from err
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)