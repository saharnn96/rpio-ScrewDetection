"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""


def request_coordinates(node, *args):
    return node.call_service("coordinates", *args)


def request_screen_coords(node, *args):
    return node.call_service("screen_coords", *args)


def request_get_translation_T_cam2gripper(node, *args):
    return node.call_service("get_translation_T_cam2gripper", *args)


def request_get_exposure(node, *args):
    return node.call_service("get_exposure", *args)


def request_set_exposure(node, *args):
    return node.call_service("set_exposure", *args)
