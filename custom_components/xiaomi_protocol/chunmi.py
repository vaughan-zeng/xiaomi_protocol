"""Chunmi appliance status, recipe, rice, and taste enumerations.

Enum member names intentionally preserve the Chinese labels exposed as
Home Assistant sensor states for backward compatibility.
"""
from enum import Enum, IntEnum


class JuicerStatusID(IntEnum):
    待机 = 1
    烹饪 = 2
    暂停 = 3
    预约 = 4
    休眠 = 5
    保温 = 6
    完成 = 7
    保温完成 = 8
    故障 = 11


class CookerStatusID(IntEnum):
    待机 = 1
    烹饪 = 2
    保温 = 3
    预约 = 4
    设置5 = 5
    设置6 = 6
    设置7 = 7
    故障 = 8
    完成 = 9


class CookModeID(IntEnum):
    精煮饭 = 2756
    快煮饭 = 2757
    煮粥 = 2758
    保温 = 2759
    糙米饭 = 2760
    炖汤 = 2761
    米饭_香甜煮 = 2762
    米饭_极速煮 = 2763    #00000000a
    再加热 = 2764        #0000000b
    蛋糕 = 2765
    酸奶 = 2766

    小米粥 = 467
    杂粮饭 = 495
    新加坡鸡油饭 = 3083   #00000c0b

class RiceID(IntEnum):
    东北米 = 1
    细苗米 = 2
    糯米 = 3
    珍珠米 = 4
    泰国香米 = 5
    秋田小町 = 6
    湖南米 = 7
    江浙米 = 8
    知吾煮五常有机米 = 39867    #9bbb
    胚芽米 = 40166  #9ce6
    紫米 = 40167    #9ce7

class TasteID(IntEnum):
    松软可口_软 = 0
    香糯适口_中 = 1
    劲道Q弹_硬 = 2

