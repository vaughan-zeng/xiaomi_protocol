"""Support for Xiaomi Protocol device."""
import logging
from typing import Any
import datetime
import aiohttp
import shutil
import asyncio
from pathlib import Path
import os
import re
from haffmpeg.core import HAFFmpeg
from homeassistant.components import ffmpeg
from homeassistant.components.ffmpeg import DATA_FFMPEG
from miio import DeviceException

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    CONF_MODEL,
    Platform,
)
from homeassistant.components.media_player import (
    MediaPlayerEntity, 
    MediaPlayerEntityFeature,
    MediaPlayerState,
    MediaType,
)
from homeassistant.util import Throttle


from .const import (
    DOMAIN,
    KEY_COORDINATOR,
    KEY_DEVICE,
    MODELS,
    PROTOCOL,
    MODEL_COR_FEATURE_MAP,
)
from .device import (
    BaseLANMIoTCoordinatedEntity,
    BaseMiioCoordinatedEntity,
)
from .helpers import generate_miot_unique_id


_LOGGER = logging.getLogger(__name__)

PLATFORM = Platform.MEDIA_PLAYER
DATA_KEY = "media_player.xiaomi_protocol"
UPDATE_STATION_LIST_INTERVAL = datetime.timedelta(minutes=15)
DEFAULT_TTS_PATH = "tts"
AUDIO_CACHE_DAYS = 7

async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Xiaomi Protocol Media Player from a config entry."""

    await async_setup_coordinated_entry(hass, config_entry, async_add_entities)


async def async_setup_coordinated_entry(hass, config_entry, async_add_entities):
    """Set up the Xiaomi Protocol Coordinated Media Player from a config entry."""

    entities: list[MediaPlayerEntity] = []
    model: str = config_entry.data[CONF_MODEL]
    device_unique_id = config_entry.unique_id
    device = hass.data[DOMAIN][config_entry.entry_id][KEY_DEVICE]
    coordinator = hass.data[DOMAIN][config_entry.entry_id][KEY_COORDINATOR]

    if DATA_KEY not in hass.data:
        hass.data[DATA_KEY] = {}

    device_all_features = MODEL_COR_FEATURE_MAP[model][PLATFORM]

    is_miot = MODELS[model][PROTOCOL] == "miot"
    if is_miot:
        ClassName = LANMIoTCoordinatedMediaPlayer
    else:
        ClassName = MiioCoordinatedMediaPlayer

    for description in device_all_features:
        if is_miot:
            # entity_unique_id = f"{device_unique_id}_siid{description.siid}_piid{description.piid}"
            entity_unique_id = generate_miot_unique_id(device_unique_id, description)
        else:
            entity_unique_id = f"{device_unique_id}_{description.key}"

        entities.append(
            ClassName(device, config_entry, entity_unique_id, coordinator, description)
        )

    async_add_entities(entities)


class LANMIoTCoordinatedMediaPlayer(BaseLANMIoTCoordinatedEntity, MediaPlayerEntity):
    """Representation of Coordinated Xiaomi Protocol Media Player."""


class MiioCoordinatedMediaPlayer(BaseMiioCoordinatedEntity, MediaPlayerEntity):
    """Representation of Coordinated Miio Media Player."""

    def __init__(self, device, entry, unique_id, coordinator, description):
        """Initialize the Coordinated Miio Media Player."""
        super().__init__(device, entry, unique_id, coordinator, description)

        self._attr_app_name = description.app_name
        self._attr_media_content_type = description.media_content_type
        self._attr_supported_features = description.supported_features

        # self._get_prop = False
        self._virtual_off = True
        self._station_list_total = []
        self._favorites_station_list = []
        # self._tts_base_path = self.hass.config.path(DEFAULT_TTS_PATH)
        self._tts_base_path = None
        # self._tts_path.mkdir(exist_ok=True)

        # self._async_update_station_list()
        # self._async_generate_source_list_on_demand()
        # # self._async_get_tts_base_path()
        # self._determine_entity_state()


    async def async_added_to_hass(self):
        """Run when entity is added to Home Assistant."""
        await super().async_added_to_hass()
        await self._async_update_station_list()
        await self._async_generate_source_list_on_demand()
        self._determine_entity_state()


    @callback
    def _handle_coordinator_update(self):
        """Handle updated data from the coordinator."""
        _LOGGER.debug("Handling updated media player data from coordinator")
        self._determine_entity_state()
        self.async_write_ha_state()


    def _determine_entity_state(self):
        """Update entity state from coordinator data."""
        # {'current_program': 764, 'current_progress': 0, 'current_volume': 40, 'current_status': 'pause'}
        data = self.coordinator.data
        self._attr_media_track = self._extract_value_from_attribute(data, "current_program")
        self._attr_volume_level = int(self._extract_value_from_attribute(data, 'current_volume')) / 100
        self._attr_state = self._parse_device_state(self._extract_value_from_attribute(data, self._key))

        # Current station name, image url, program name, selected station
        current_station_dict = self._get_station_info(self._attr_media_track)
        if current_station_dict == None:
            self._attr_media_image_url = None
            self._attr_media_title = None
            self._attr_media_artist = str(self._attr_media_track) + ' ' + '此电台当前失效，请到app内确认！'
            self._attr_source = None
        else:
            self._attr_media_image_url = current_station_dict['coverLarge']
            self._attr_media_artist = current_station_dict['name']
            self._attr_source = str(self._attr_media_track) + ' ' + self._attr_media_artist
            if 'programName' not in current_station_dict:
                self._attr_media_title = '没有当前节目名'
            else:
                self._attr_media_title = current_station_dict['programName']


        _LOGGER.debug("State: %s, Track: %s, title: %s, Vol: %s, ", 
                      self._attr_state,
                      self._attr_media_track,
                      self._attr_media_title,
                      self._attr_volume_level,
        )

    def _parse_device_state(self, status: str) -> str:
        """Parse raw device status."""
        if status == "run":
            self._virtual_off = False
            return MediaPlayerState.PLAYING
        else:
            if self._virtual_off:
                return MediaPlayerState.OFF
            else:
                return MediaPlayerState.PAUSED


    # Periodically fetch the full online radio station catalog
    @Throttle(UPDATE_STATION_LIST_INTERVAL)
    async def _async_update_station_list_periodically(self):
        _LOGGER.debug('Scheduled crawler: Fetching radio station list from web')
        await self._async_update_station_list()

    async def _async_update_station_list_on_demand(self):
        _LOGGER.debug('On-demand crawler: Fetching radio station list from web')
        await self._async_update_station_list()

    async def _async_update_station_list(self):
        """Update station list from Ximalaya API."""
        async with aiohttp.ClientSession() as session:
            self._station_list_total = []
            for category_id in range(1,20):
                url = 'http://live.ximalaya.com/live-web/v2/radio/category?categoryId='\
                    + str(category_id) +'&pageNum=1&pageSize=300'
                try:
                    async with session.get(url, timeout=10) as resp:
                        resp.raise_for_status()
                        data = await resp.json()

                        # Safely access nested fields with defaults
                        outer_data = data.get("data", {})
                        total_size = outer_data.get("totalSize", 0)
                        inner_data_list = outer_data.get("data", [])

                        if total_size > 0:
                            self._station_list_total.extend(inner_data_list)
                        _LOGGER.debug('Updated station list. categor_id: %s, total size: %s', category_id, total_size)

                except (aiohttp.ClientError, asyncio.TimeoutError) as err:
                    _LOGGER.warning("Failed to update station list: %s", err)


    # Fetch favorite radio stations stored on the AC Partner / Gateway
    async def _async_update_favorites(self) -> None:
        """Update favorite stations from device."""
        _LOGGER.debug("Updating favorite stations")
        self._favorites_station_list = []
        page = 0
        while True:
            try:
                channels = self._device.device.send("get_channels", {"start": page * 10})

                if not (chs := channels.get("chs")):
                    if page == 0:
                        _LOGGER.warning(
                            "No favorite radio stations found on gateway %s. "
                            "Please favorite at least one station in the Mi Home app.",
                            self.entity_id,
                        )
                    else:
                        _LOGGER.debug(
                            "No more favorite radio stations on page %d for %s",
                            page + 1,
                            self.entity_id,
                        )
                    break
                self._favorites_station_list.extend(chs)
                page += 1
            except DeviceException as err:
                _LOGGER.error("Error fetching favorites: %s", err)
                break

        return self._favorites_station_list

    # Build media_player source list from favorite stations
    @Throttle(UPDATE_STATION_LIST_INTERVAL)
    async def _async_generate_source_list_periodically(self):
        _LOGGER.debug('Scheduled: Generate source list.')
        await self._async_generate_source_list()

    async def _async_generate_source_list_on_demand(self):
        _LOGGER.debug('On-demand: Generate source list.')
        await self._async_generate_source_list()

    async def _async_generate_source_list(self):
        """Generate source list from favorites."""
        favorites_station_list = await self._async_update_favorites()
        _LOGGER.debug("Favorite stations for %s: %s", self.entity_id, favorites_station_list)
        self._attr_source_list = []
        for station in favorites_station_list:
            station_id = station.get("id")
            if info := self._get_station_info(station_id):
                self._attr_source_list.append(f"{station_id} {info['name']}")
            else:
                self._attr_source_list.append(f"{station_id} 此电台当前失效，请到app内确认！")
                _LOGGER.warning(
                    "Favorite station %s on %s is not in the fetched station list; "
                    "it may be unavailable, please verify in the Mi Home app.",
                    station_id,
                    self.entity_id,
                )
        _LOGGER.debug("Generate source list from favorites.")


    def _get_station_info(self, station_id):
        """Get station info from cached list."""
        total = len(self._station_list_total)
        _LOGGER.debug("Cached station count: %s, looking up station id: %s", total, station_id)
        return next((s for s in self._station_list_total if s.get("id") == station_id), None)


    async def async_turn_on(self) -> None:
        """Turn the media player on."""
        await self._async_update_station_list_on_demand()
        await self._async_generate_source_list_on_demand()
        # await self.async_media_play()
        self._virtual_off = False
        self._attr_state = MediaPlayerState.ON
        self.async_write_ha_state()


    async def async_turn_off(self) -> None:
        """Turn the media player off."""
        await self.async_media_pause()
        self._virtual_off = True
        self._attr_state = MediaPlayerState.OFF
        self.async_write_ha_state()


    # async def async_mute_volume(self, mute: bool) -> None:
    #     """Mute the volume."""
    #     await self.hass.async_add_executor_job(self.mute_volume, mute)


    async def async_set_volume_level(self, volume: float) -> None:
        """Set volume level, range 0..1."""
        result = await self._try_command(
            'Set volume level failed', self._device.device.send, 'volume_ctrl_fm',[str(volume * 100)]
        )
        # if result:
        #     self.async_write_ha_state()
        #     _LOGGER.debug("Set volume level to: %s", volume)


    async def async_media_play(self) -> None:
        """Start or resume playback."""
        result = await self._try_command(
            "Media play turn on failed", self._device.device.send, 'play_fm', ["on"]
        )
        if result:
            self._attr_state = MediaPlayerState.PLAYING
            self.async_write_ha_state()
            _LOGGER.debug("Turn on media player: %s", self._name)


    async def async_media_pause(self) -> None:
        """Pause playback."""
        result = await self._try_command(
            "Media play turn off failed", self._device.device.send, 'play_fm', ["off"]
        )
        if result:
            self._attr_state = MediaPlayerState.PAUSED
            self.async_write_ha_state()
            _LOGGER.debug("Turn off media player: %s", self._name)


    async def async_media_previous_track(self) -> None:
        """Skip to previous track."""
        if await self._async_change_station('previous'):
            self.async_write_ha_state()
            _LOGGER.debug("Changed to previous track")


    async def async_media_next_track(self) -> None:
        """Skip to next track."""
        if await self._async_change_station('next'):
            self.async_write_ha_state()
            _LOGGER.debug("Changed to next track")

# Manually refresh current channel after switching stations

    # async def async_media_seek(self, position: float) -> None:
    #     """Send seek command."""
    #     await self.hass.async_add_executor_job(self.media_seek, position)


    async def async_play_media(self, media_type: str, media_id: str, **kwargs) -> None:
        _LOGGER.debug(
            "Playing media: type=%s, id=%s, kwargs=%s",
            media_type,
            media_id,
            kwargs,
        )
        try:
            # Validate media type
            if media_type != "music":
                raise ValueError(f"Unsupported media type: {media_type}")

            # Safely extract filename
            filename = self._safe_extract_filename(media_id)

            # Resolve paths
            tts_dir = self.hass.config.path("tts")
            www_dir = self.hass.config.path("www")
            base_url = self._get_base_url()

            # File handling and off-loop signature validation
            src_mp3 = Path(tts_dir) / filename
            await self.hass.async_add_executor_job(self._validate_extension, src_mp3)
            tmp_aac = Path(tts_dir) / f"{filename.stem}.aac"
            dst_aac = Path(www_dir) / tmp_aac.name

            # Convert audio asynchronously
            if not await self._async_convert_audio(src_mp3, tmp_aac):
                raise RuntimeError("Audio conversion failed")

            # Move converted file atomically
            await self.hass.async_add_executor_job(shutil.move, str(tmp_aac), str(dst_aac))

            # Download and play audio on gateway
            if not await self._async_download_and_play(dst_aac, base_url):
                raise RuntimeError("Playback failed")

        except Exception as e:
            self._log_error(e)
            raise
        finally:
            await self._cleanup_temp_files([tmp_aac, dst_aac])


    async def async_select_source(self, source: str) -> None:
        """Select input source."""
        for i in range(len(self._attr_source_list)):
            if source in self._attr_source_list[i]:
                code = self._attr_source_list[i].split(' ',1)[0]
                break
        result = await self._try_command(
            f"Select source {source} (code: {code}) failed",
            self._device.device.send, 'play_specify_fm', {'id': int(code), 'type': 0}
        )
        if result:
            self._attr_source = source  # Update currently selected source
            self.async_write_ha_state()
            _LOGGER.debug(
                "Selected source: %s (Code: %d), Current sources: %s",
                source, code, self._attr_source_list
            )


    # async def async_select_sound_mode(self, sound_mode: str) -> None:
    #     """Select sound mode."""
    #     await self.hass.async_add_executor_job(self.select_sound_mode, sound_mode)



    async def _async_change_station(self, direction):
        """Change station in specified direction."""
        if not self._favorites_station_list:
            _LOGGER.warning(
                "No favorite radio stations found on %s. "
                "Please favorite at least one station in the Mi Home app.",
                self._friendly_name,
            )
            return

        current_id = self._attr_media_track
        current_index = next((i for i, s in enumerate(self._favorites_station_list) 
                            if s.get("id") == current_id), 0)

        new_index = {
            "next": (current_index + 1) % len(self._favorites_station_list),
            "previous": (current_index - 1) % len(self._favorites_station_list)
        }.get(direction, 0)

        new_station = self._favorites_station_list[new_index]
        return await self._try_command(
            f"Changed to {direction} track failed", self._device.device.send, "play_specify_fm", {'id': new_station["id"], 'type': 0})


    def _safe_extract_filename(self, media_id: str) -> Path:
        """Safely extract and validate filename from media_id."""
        # Extract filename portion after tts_proxy/
        if "tts_proxy/" not in media_id:
            raise ValueError("Invalid media_id format")
        
        # Safely construct path with pathlib
        filename = Path(media_id.split("tts_proxy/", 1)[1])
        
        # Defend against path traversal
        if ".." in filename.parts:
            raise ValueError("Path traversal detected")
        
        # Validate expected filename format
        if not re.match(r"^[a-f0-9]{32}_[a-z]{2}_\d+_[a-z]+\.mp3$", filename.name):
            raise ValueError("Invalid filename pattern")
        
        return filename

    def _validate_extension(self, filename: Path) -> None:
        """Validate file extension and audio header signature."""
        allowed_extensions = {'.mp3', '.aac', '.wav'}
        
        # Check allowed file extensions
        if filename.suffix.lower() not in allowed_extensions:
            raise ValueError(f"Unsupported file type: {filename.suffix}")
        
        # Verify actual audio file header bytes
        with open(filename, 'rb') as f:
            header = f.read(16)
            if not header.startswith(b'ID3') and not header.startswith(b'\xFF\xFB'):
                raise ValueError("Invalid audio file signature")

    async def _async_convert_audio(self, input_path: Path, output_path: Path) -> bool:
        """Convert audio to AAC asynchronously using ffmpeg."""
        ffmpeg = HAFFmpeg(self.hass.data[DATA_FFMPEG].binary)
        return await ffmpeg.async_run(
            input_source=str(input_path),
            output=str(output_path),
            extra_cmd="-vn -c:a aac -strict -2 -b:a 64K -y".split(),
            timeout=30
        )

    async def _async_download_and_play(self, audio_path: Path, base_url: str) -> bool:
        """Download audio onto gateway and play."""
        music_id = 99999  # User music slot ID
        url = f"{base_url}/local/{audio_path.name}"
        
        # Send download command
        if not await self._async_send_command("download_user_music", [music_id, url]):
            return False

        # Poll download progress with timeout
        try:
            async with asyncio.timeout(30):
                while not await self._async_check_download(music_id):
                    await asyncio.sleep(1)
        except TimeoutError:
            _LOGGER.warning("Download timeout")
            return False

        # Play downloaded audio
        return await self._async_send_command("play_music", [music_id])

    async def _async_check_download(self, music_id: int) -> bool:
        """Check gateway download progress."""

        result = await self._try_command(
            "Get download progress failed", 
            self._device.device.send, "get_download_progress", [music_id]
        )
        return result.get(str(music_id)) == 100


