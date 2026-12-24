import asyncio
import logging
from miio import __version__ as miio_version
from packaging import version

_LOGGER = logging.getLogger(__name__)

def patch_miio_sync_calls():
    """Smart patch for different miio versions."""
    try:
        # Newer python-miio versions do not need patching
        if version.parse(miio_version) >= version.parse("0.5.12"):
            _LOGGER.debug("Using modern miio version %s", miio_version)
            return

        from miio.integrations.light.yeelight import spec_helper
        
        # Dynamically detect loading method
        loader = getattr(spec_helper, 'load_specs', None) or \
                 getattr(spec_helper, '_load_specs', None)
        
        if loader is None:
            _LOGGER.debug("No specs loader found in miio")
            return

        async def async_load():
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(None, loader)
        
        # Apply patch under the same attribute name
        setattr(spec_helper, 'load_specs', async_load)
        _LOGGER.debug("Successfully patched miio specs loader")

    except Exception as ex:
        _LOGGER.warning("Patching miio failed: %s", str(ex), exc_info=True)