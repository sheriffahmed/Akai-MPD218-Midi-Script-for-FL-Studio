# name=Akai MPD218
# supportedDevices=MPD218

import midi
import device
import channels
import general
import mixer
import ui

DEBUG = True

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

# >>>>> Config Variables <<<<<<<
RELATIVE_MODE = "twos_complement"
CHANNEL_PAN_RESOLUTION = midi.EKRes
DELTA_SENSITIVITY_FACTOR = 0.1
LINKED_CONTROL_RESOLUTION = midi.EKRes
LINKED_CONTROL_SENSITIVITY_FACTOR = 0.1
SMOOTH_SPEED = 0

def log(message):
    if DEBUG:
        print("[MPD218]", message)


def is_control_change(event):
    return (event.status & 0xF0) == midi.MIDI_CONTROLCHANGE


def get_channel(event):
    return event.status & 0x0F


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


def get_delta_sensitivity(delta):
    return abs(delta) * DELTA_SENSITIVITY_FACTOR


def get_selected_channel_pan_event_id():
    return midi.REC_Chan_Pan + channels.getRecEventId(channels.channelNumber())


def increment_selected_channel_pan(delta):
    event_id = get_selected_channel_pan_event_id()
    resolution = CHANNEL_PAN_RESOLUTION * get_delta_sensitivity(delta)

    new_value = channels.incEventValue(
        event_id,
        delta,
        resolution,
    )

    general.processRECEvent(
        event_id,
        new_value,
        midi.REC_UpdateValue | midi.REC_UpdateControl | midi.REC_ShowHint,
    )

    if DEBUG:
        log(
            "Selected channel pan | channel={0} | eventId={1} | "
            "delta={2} | newValue={3} | res={4}".format(
                channels.channelNumber(),
                event_id,
                delta,
                new_value,
                resolution,
            )
        )

def get_encoder_resolution(delta):
    return LINKED_CONTROL_RESOLUTION * abs(delta) * LINKED_CONTROL_SENSITIVITY_FACTOR


def get_remote_control_id(event):
    return midi.EncodeRemoteControlID(
        device.getPortNumber(),
        event.midiChan,
        event.data1,
    )


def get_linked_event_id(event):
    control_id = get_remote_control_id(event)
    return device.findEventID(control_id)


def increment_linked_parameter(event, delta):
    event_id = get_linked_event_id(event)

    if event_id == midi.REC_InvalidID:
        if DEBUG:
            log(
                "No linked parameter found | cc={0} | channel={1}".format(
                    event.data1,
                    event.midiChan + 1,
                )
            )

        return False

    resolution = get_encoder_resolution(delta)

    mixer.automateEvent(
        event_id,
        delta,
        midi.REC_Controller,
        SMOOTH_SPEED,
        1,
        resolution,
    )

    if DEBUG:
        try:
            param_name = device.getLinkedParamName(event_id)
        except Exception:
            param_name = "Linked parameter"

        log(
            "Linked parameter incremented | {0} | eventId={1} | "
            "cc={2} | delta={3} | res={4}".format(
                param_name,
                event_id,
                event.data1,
                delta,
                resolution,
            )
        )

        try:
            ui.setHintMsg("{0} | delta {1}".format(param_name, delta))
        except Exception:
            pass

    return True

def OnInit():
    log("Initialized.")


def OnMidiMsg(event):
    if not is_control_change(event):
        return

    cc = event.data1

    if cc not in ENCODER_CCS:
        return

    delta = decode_relative_value(event.data2, RELATIVE_MODE)

    if DEBUG:
        log(
            "CC {0} | value={1} | delta={2} | channel={3}".format(
                cc,
                event.data2,
                delta,
                get_channel(event) + 1,
            )
        )

    if delta == 0:
        event.handled = True
        return

    if increment_linked_parameter(event, delta):
        event.handled = True
        return

    return