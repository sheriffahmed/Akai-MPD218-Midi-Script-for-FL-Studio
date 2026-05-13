# name=Akai MPD218
# supportedDevices=MPD218

import midi
import device
import channels
import general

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

RELATIVE_MODE = "twos_complement"
CHANNEL_PAN_RESOLUTION = midi.EKRes
DELTA_SENSITIVITY_FACTOR = 0.1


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

    if cc == BANK_A_KNOB_1_CC_VALUE:
        increment_selected_channel_pan(delta)
        event.handled = True
        return