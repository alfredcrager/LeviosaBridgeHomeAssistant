"""The Leviosa Shades Zone base entity."""
import logging

from homeassistant.components.cover import (
    CoverDeviceClass,
    CoverEntity,
    CoverEntityFeature,
)
from homeassistant.const import CONF_HOST
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.device_registry import DeviceInfo

from .aioleviosa import LeviosaShadeGroup as tShadeGroup
from .aioleviosa import LeviosaZoneHub as tZoneHub
from .const import BLIND_GROUPS, DEVICE_MAC, DOMAIN, MANUFACTURER, MODEL

_LOGGER = logging.getLogger(__name__)

PARALLEL_UPDATES = 1


async def async_setup_entry(hass, entry, async_add_entities):
    """Set up the Leviosa shade groups."""
    _LOGGER.debug(
        "Setting up %s[%s]: %s",
        entry.domain,
        entry.title,
        entry.entry_id,
    )
    hub_name = entry.title
    hub_mac = entry.data[DEVICE_MAC]
    hub_ip = entry.data[CONF_HOST]
    blind_groups = entry.data[BLIND_GROUPS]
    _LOGGER.debug("Groups to create: %s", blind_groups)
    hub = tZoneHub(
        hub_ip=hub_ip, hub_name=hub_name, websession=async_get_clientsession(hass)
    )
    await hub.getHubInfo()  # Check all is good
    # hub.groups.pop()  # Remove default all group, as our entities have it already
    _LOGGER.debug("Hub object created, FW: %s", hub.fwVer)
    entities = []
    for blind_group in blind_groups:
        _LOGGER.debug("Adding blind_group: %s", blind_group)
        new_group_obj = hub.AddGroup(blind_group)
        entities.append(
            LeviosaBlindGroup(
                hub_mac + "-" + str(new_group_obj.number),
                new_group_obj,
            )
        )
    async_add_entities(entities)


class LeviosaBlindGroup(CoverEntity):
    """Represents a Leviosa shade group entity."""

    def __init__(self, blind_group_id, blind_group_obj: tShadeGroup):
        """Initialize the shade group."""
        self._blind_group_id = blind_group_id
        self._blind_group_obj = blind_group_obj
        
        # Populate initial/default device_info in __init__
        self._attr_device_info = DeviceInfo(
            identifiers = {(DOMAIN, self._blind_group_obj.Hub.hub_ip)},
            name = self._blind_group_obj.Hub.name,
            manufacturer = MANUFACTURER,
            model = MODEL,
        )
        
        _LOGGER.debug(
            "Creating cover.%s, UID: %s",
            self._blind_group_obj.name,
            self._blind_group_id,
        )

    @property
    def name(self):
        """Name of the device."""
        return self._blind_group_obj.name

    @property
    def unique_id(self):
        """Return a unique ID for this device."""

        return self._blind_group_id

    @property
    def assumed_state(self):
        """Return True because the Zone does not report actual shade state."""

        return True

    @property
    def current_cover_position(self):
        """Indicate that we do not go to the device to know its state."""
        return self._blind_group_obj.position

    @property
    def should_poll(self):
        """Return True so Home Assistant polls this entity."""

        return True

    @property
    def supported_features(self):
        """Bitmap indicating which features this device supports."""

        return CoverEntityFeature.OPEN | CoverEntityFeature.CLOSE | CoverEntityFeature.STOP

    @property
    def device_class(self):
        """Indicate we're managing a Roller blind motor group."""

        return CoverDeviceClass.SHADE

    @property
    def is_opening(self):
        """Is the blind group opening?."""

        return False

    @property
    def is_closing(self):
        """Is the blind closing?."""

        return False

    @property
    def is_closed(self):
        """Is the blind group currently closed?."""
        return self._blind_group_obj.position == 0

    async def async_close_cover(self, **kwargs):
        """Close the cover."""
        await self._blind_group_obj.close()

    async def async_open_cover(self, **kwargs):
        """Open the cover."""
        await self._blind_group_obj.open()

    async def async_stop_cover(self, **kwargs):
        """Stop the cover."""
        await self._blind_group_obj.stop()

    async def next_down_pos(self):
        """Move to the next position down."""
        await self._blind_group_obj.down()

    async def next_up_pos(self):
        """Move to the next position up."""
        await self._blind_group_obj.up()