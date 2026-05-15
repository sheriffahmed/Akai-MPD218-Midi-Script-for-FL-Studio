# Akai MPD218 FL Studio MIDI Script

A lightweight FL Studio Python MIDI script for the Akai MPD218. The script focuses on making the MPD218’s endless encoders behave like relative controls when linked to automatable FL Studio parameters.

The pads are not currently customized by this script. They are left to FL Studio’s normal MIDI handling. This may change in the future.

## Purpose

The MPD218 knobs can send values that FL Studio may interpret as absolute MIDI CC values. When that happens, linked parameters can jump between low and high values instead of moving smoothly.

This script decodes the MPD218 encoder messages as increment/decrement movements, finds the FL Studio parameter linked to the encoder, and updates that parameter relatively.

## Requirements

- FL Studio with Python MIDI scripting support
- Akai MPD218
- Akai MPD218 Editor
- MPD218 knobs configured as `INC/DEC 2`
- Included MPD218 Editor preset for easier setup

## Features

- Supports the 18 MPD218 encoder CCs across Banks A, B, and C
- Uses relative encoder movement instead of absolute CC behavior
- Preserves faster encoder turns by using larger incoming delta values
- Dynamically controls linked FL Studio parameters
- Caches linked FL Studio event IDs for better performance
- Leaves unlinked controls unhandled so FL Studio can still learn them through **Link to controller**

## Included MPD218 Editor Preset

This repository includes an MPD218 Editor preset to make setup easier.

Use the preset to configure the MPD218 knobs for the expected `INC/DEC 2` behavior and CC mappings. After loading the preset in the Akai MPD218 Editor, send or upload the preset to the MPD218 before using the script in FL Studio.

You can still configure the MPD218 manually if needed. The script only requires that the encoder CC numbers match the values defined in the script and that the knobs are set to `INC/DEC 2`.

## MPD218 Editor Setup

In the Akai MPD218 Editor, configure each knob like this:

```text
Type: INC/DEC 2
MIDI Channel: 1
MIDI CC: your assigned CC number
```

The script currently expects these CC values:

```text
Bank A: 3, 9, 12, 13, 14, 15
Bank B: 16, 17, 18, 19, 20, 21
Bank C: 22, 23, 24, 25, 26, 27
```

If your MPD218 preset uses different CC numbers, update the `BANK_*_KNOB_*_CC_VALUE` constants in the script.

## Installation

1. Load the included MPD218 Editor preset in the Akai MPD218 Editor, then send/upload it to the MPD218.

2. Create a folder for the script inside FL Studio’s user hardware scripts folder:

```text
Documents\Image-Line\FL Studio\Settings\Hardware\Akai MPD218
```

3. Place the script file in that folder:

```text
device_Akai MPD218.py
```

4. Open FL Studio.

5. Go to:

```text
Options > MIDI Settings
```

6. Select the MPD218 under **Input**.

7. Enable the controller.

8. Set the controller type to:

```text
Akai MPD218 (user)
```

## Usage

1. Right-click an automatable parameter in FL Studio.
2. Choose **Link to controller**.
3. Move one of the MPD218 encoders.
4. After the link is created, the encoder should increment or decrement the parameter instead of jumping to absolute values.

Faster encoder turns should move the linked parameter by larger amounts.

## Configuration

The encoder feel is mainly controlled by these values:

```python
LINKED_CONTROL_RESOLUTION = midi.EKRes
LINKED_CONTROL_SENSITIVITY_FACTOR = 0.1
SMOOTH_SPEED = 0
```

To make encoder movement finer, lower `LINKED_CONTROL_SENSITIVITY_FACTOR`.

To make encoder movement faster, raise `LINKED_CONTROL_SENSITIVITY_FACTOR`.

## Relative Encoder Mode

The script currently uses:

```python
RELATIVE_MODE = "twos_complement"
```

This expects the MPD218 to send values like:

```text
1, 2, 3       = increment
127, 126, 125 = decrement
```

This matches the tested `INC/DEC 2` behavior from the MPD218 Editor.

## Performance Notes

The script caches linked FL Studio event IDs so it does not need to repeatedly search for the linked parameter on every encoder movement.

The cache is cleared when FL Studio reports that remote links changed.

```python
def OnRefresh(flags):
    if flags & midi.HW_Dirty_RemoteLinks:
        LINKED_EVENT_ID_CACHE.clear()
```

## Troubleshooting

### Parameters jump between low and high values

Make sure the MPD218 knobs are set to `INC/DEC 2`, not normal `CC` mode. Loading the included MPD218 Editor preset should apply the expected knob mode and CC mappings.

### The linked parameter does not move

Confirm that the knob’s CC number is included in the `ENCODER_CCS` set.

### The script does not appear in FL Studio

Make sure the script starts with:

```python
# name=Akai MPD218
# supportedDevices=MPD218
```

Also make sure the script is inside a subfolder of FL Studio’s `Settings\Hardware` folder.

## Current Scope

This script currently focuses only on relative encoder behavior for linked FL Studio parameters.

It does not currently add custom pad mappings, transport controls, LED feedback, or fixed control pages.

