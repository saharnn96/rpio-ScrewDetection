"""rpclpy message topic for the modelled platform services."""


def service_topic(config):
    namespace = config.get("Observation_Config", {}).get("namespace", "deployment")
    return f"screw/{namespace}/core"
