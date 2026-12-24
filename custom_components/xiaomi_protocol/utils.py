from enum import Enum
from typing import List, Union


def enum_values(enum_list: Union[List[Enum], tuple]) -> List[str]:
    """Convert a list/tuple of Enum members into their string values for Home Assistant.

    Args:
        enum_list (list or tuple): List or tuple of Enum members.

    Returns:
        List[str]: List of each Enum member's `.value`.
    """
    return [e.value for e in enum_list if isinstance(e, Enum)]
