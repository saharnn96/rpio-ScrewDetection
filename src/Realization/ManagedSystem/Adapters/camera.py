"""RealSense camera shared by the field and light-box deployments."""
import time

import numpy as np


class RealSenseCamera:
    """Capture aligned colour and depth frames with manual exposure."""

    def __init__(self, width=1280, height=720, exposure_us=2500):
        import pyrealsense2 as rs

        self._rs = rs
        self.pipeline = rs.pipeline()
        cfg = rs.config()
        cfg.enable_stream(rs.stream.color, width, height, rs.format.bgr8, 30)
        cfg.enable_stream(rs.stream.depth, width, height, rs.format.z16, 30)
        self.align = rs.align(rs.stream.color)
        self.pipeline.start(cfg)

        try:
            # Warm-up and exposure lock.
            self.pipeline.wait_for_frames(5000)
            self._sensor = self.pipeline.get_active_profile().get_device().query_sensors()[1]
            self._sensor.set_option(rs.option.exposure, exposure_us)
            self.exposure_us = exposure_us
        except BaseException:
            self.close()
            raise

        self.last_depth_frame = None  # aligned depth of the last color frame

    def get_color_image(self):
        frames = self.align.process(self.pipeline.wait_for_frames(5000))
        color = frames.get_color_frame()
        self.last_depth_frame = frames.get_depth_frame()
        return np.asanyarray(color.get_data())

    def get_depth_snapshot(self):
        """Depth data aligned to the last color frame, in the plain-dict form
        `detection_core`'s coord-transform helpers consume."""
        df = self.last_depth_frame
        if df is None:
            return None
        intr = df.profile.as_video_stream_profile().intrinsics
        return {
            "depth_image": np.asanyarray(df.get_data()),
            "fx": intr.fx, "fy": intr.fy,
            "ppx": intr.ppx, "ppy": intr.ppy,
            "depth_units": df.get_units(),
        }

    # --- exposure control -----------------------------------------------
    def get_exposure(self):
        return self.exposure_us

    def set_exposure(self, exposure_us):
        self.exposure_us = exposure_us
        self._sensor.set_option(self._rs.option.exposure, exposure_us)
        print(f"Exposure time set to: {exposure_us}")
        time.sleep(0.2)  # let the camera adjust

    def close(self):
        try:
            self.pipeline.stop()
        except Exception:
            pass  # already stopped / never started
