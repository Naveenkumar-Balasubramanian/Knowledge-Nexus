# CAN bus

CAN is the main in-vehicle network for ECUs. Classic CAN frames have no sender address and no authentication, so any node on the bus can send any message ID.

Common attacks are spoofing (sending a fake message ID), fuzzing (random frames) and denial of service (flooding with a high-priority ID).

AUTOSAR SecOC adds a truncated MAC and a freshness value to protect important messages.
