"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from functools import partialmethod

from maplek.runtime import MapleNode


class Pendant(MapleNode):
    request_coordinates = partialmethod(MapleNode.call_service, "coordinates")
    request_screen_coords = partialmethod(MapleNode.call_service, "screen_coords")
    request_get_translation_T_cam2gripper = partialmethod(MapleNode.call_service, "get_translation_T_cam2gripper")
    request_get_exposure = partialmethod(MapleNode.call_service, "get_exposure")
    request_set_exposure = partialmethod(MapleNode.call_service, "set_exposure")
