# name=Akai MPD218
# supportedDevices=MPD218

import midi
import device
import mixer

DEBUG = False

BANK_A_KNOB_1_CC_VALUE = 3
BANK_A_KNOB_2_CC_VALUE = 9
BANK_A_KNOB_3_CC_VALUE = 12
BANK_A_KNOB_4_CC_VALUE = 13
BANK_A_KNOB_5_CC_VALUE = 14
BANK_A_KNOB_6_CC_VALUE = 15

BANK_B_KNOB_1_CC_VALUE = 16
BANK_B_KNOB_2_CC_VALUE = 17
BANK_B_KNOB_3_CC_VALUE = 18
BANK_B_KNOB_4_CC_VALUE = 19
BANK_B_KNOB_5_CC_VALUE = 20
BANK_B_KNOB_6_CC_VALUE = 21

BANK_C_KNOB_1_CC_VALUE = 22
BANK_C_KNOB_2_CC_VALUE = 23
BANK_C_KNOB_3_CC_VALUE = 24
BANK_C_KNOB_4_CC_VALUE = 25
BANK_C_KNOB_5_CC_VALUE = 26
BANK_C_KNOB_6_CC_VALUE = 27

ENCODER_CCS = {
    BANK_A_KNOB_1_CC_VALUE, BANK_A_KNOB_2_CC_VALUE, BANK_A_KNOB_3_CC_VALUE, BANK_A_KNOB_4_CC_VALUE, BANK_A_KNOB_5_CC_VALUE, BANK_A_KNOB_6_CC_VALUE,
    BANK_B_KNOB_1_CC_VALUE, BANK_B_KNOB_2_CC_VALUE, BANK_B_KNOB_3_CC_VALUE, BANK_B_KNOB_4_CC_VALUE, BANK_B_KNOB_5_CC_VALUE, BANK_B_KNOB_6_CC_VALUE,
    BANK_C_KNOB_1_CC_VALUE, BANK_C_KNOB_2_CC_VALUE, BANK_C_KNOB_3_CC_VALUE, BANK_C_KNOB_4_CC_VALUE, BANK_C_KNOB_5_CC_VALUE, BANK_C_KNOB_6_CC_VALUE,
}

RELATIVE_MODE = "twos_complement"

LINKED_CONTROL_RESOLUTION = midi.EKRes
LINKED_CONTROL_SENSITIVITY_FACTOR = 0.1
SMOOTH_SPEED = 0

# Cache format:
#   (port, midi_channel, cc_number) -> FL event ID
LINKED_EVENT_ID_CACHE = {}


def log(message):
    if DEBUG:
        print("[MPD218]", message)


def is_control_change(event):
    return event.midiId == midi.MIDI_CONTROLCHANGE


def decode_relative_value(value, mode):
    if mode == "twos_complement":
        if value == 0 or value == 64:
            return 0

        if value < 64:
            return value

        return value - 128

    if mode == "binary_offset":
        return value - 64

    if mode == "sign_magnitude":
        if value == 0 or value == 64:
            return 0

        if value < 64:
            return value

        return -(value - 64)

    return 0


def get_encoder_resolution(delta):
    return LINKED_CONTROL_RESOLUTION * abs(delta) * LINKED_CONTROL_SENSITIVITY_FACTOR


def get_control_cache_key(event):
    return (
        device.getPortNumber(),
        event.midiChan,
        event.data1,
    )


def get_remote_control_id(event):
    return midi.EncodeRemoteControlID(
        device.getPortNumber(),
        event.midiChan,
        event.data1,
    )


def find_linked_event_id(event):
    cache_key = get_control_cache_key(event)

    if cache_key in LINKED_EVENT_ID_CACHE:
        return LINKED_EVENT_ID_CACHE[cache_key]

    control_id = get_remote_control_id(event)
    event_id = device.findEventID(control_id)

    if event_id != midi.REC_InvalidID:
        LINKED_EVENT_ID_CACHE[cache_key] = event_id

    return event_id


def increment_linked_parameter(event, delta):
    event_id = find_linked_event_id(event)

    if event_id == midi.REC_InvalidID:
        return False

    mixer.automateEvent(
        event_id,
        delta,
        midi.REC_Controller,
        SMOOTH_SPEED,
        1,
        get_encoder_resolution(delta),
    )

    return True


def OnInit():
    LINKED_EVENT_ID_CACHE.clear()
    log("Initialized.")


def OnRefresh(flags):
    if flags & midi.HW_Dirty_RemoteLinks:
        LINKED_EVENT_ID_CACHE.clear()


def OnMidiMsg(event):
    if not is_control_change(event):
        return

    if event.data1 not in ENCODER_CCS:
        return

    delta = decode_relative_value(event.data2, RELATIVE_MODE)

    if delta == 0:
        event.handled = True
        return

    if increment_linked_parameter(event, delta):
        event.handled = True
        return

    # Leave unhandled when no link exists so FL can still learn the CC.
    return