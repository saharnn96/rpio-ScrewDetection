"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""


def check_authorization(*, authorized, has_candidate, acknowledged):
    if authorized and has_candidate and (not acknowledged):
        return 'SwapModel'
    return 'Idle'
