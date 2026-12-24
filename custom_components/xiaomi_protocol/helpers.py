"""Shared helper functions for the Xiaomi Protocol integration."""

def generate_miot_unique_id(device_id: str, desc) -> str:
    """
    Generates a unique ID for MIOT entities (compatible with attributes/actions).

    Args:
        device_id (str): The identifier of the device.
        desc (LanMIoTRequiredKeyMixin): An object containing MIOT entity details.

    Returns:
        str: A unique ID string for the MIOT entity.

    Raises:
        ValueError: If the MIOT entity lacks required fields or contains conflicting fields.
    """
    siid = desc.siid
    
    if siid is None:
        raise ValueError(f"MIOT entity must contain 'siid': {desc}")
    
    has_piid = desc.piid is not None
    has_aiid = desc.aiid is not None
    
    if has_piid and has_aiid:
        raise ValueError(f"MIOT entity cannot contain both 'piid' and 'aiid': {desc}")
    elif has_piid:
        return f"{device_id}_siid{siid}_piid{desc.piid}"
    elif has_aiid:
        return f"{device_id}_siid{siid}_aiid{desc.aiid}"
    else:
        raise ValueError(f"MIOT entity must contain either 'piid' or 'aiid': {desc}")
