---
collapsable: false
sidebarDepth: 2
---

# Home Assistant

Connect PixelIt through the [PixelIt custom integration](#pixelit-custom-integration) for direct control, playlists and liveview, or through Home Assistant's built-in [MQTT integration](https://www.home-assistant.io/integrations/mqtt/) for firmware MQTT discovery and screen commands. Both options are described below; Node-RED is optional.

## PixelIt custom integration

The [PixelIt integration](https://github.com/pixelit-project/ha-pixelit) connects Home Assistant directly to the display over WebSocket, without an MQTT broker. It uses the WebSocket control and liveview interface available in stable PixelIt firmware **3.0.0**. Home Assistant **2025.10 or newer** is required.

It provides display power and brightness controls, messages, saved screens, playlists, temporary alerts and a dashboard card mirroring the physical display. Sensor readings depend on the installed hardware; diagnostic entities are disabled initially. The liveview card receives its data through Home Assistant, so it also works through your existing remote Home Assistant access.

### Automatic controls and physical buttons

The custom integration provides **Automatic brightness** and **Automatic clock**
switches plus **Clock fallback delay**, adjustable from 1 to 86400 seconds.
The brightness switch controls ambient-light brightness adjustment at runtime.
Clock settings are saved on the display. With stable firmware **3.0.1**, changing
the automatic clock or its delay **restarts the display**; Home Assistant
reconnects and resumes its managed playback. Device state feedback updates the
controls. Clock changes also require Home Assistant to reach HTTP port **80**
on the display. The firmware clock fallback can replace displayed content independently
of Home Assistant playlists.

Each physical button enabled in the display settings has a binary sensor for its
pressed/released state and an event entity reporting `press` and `release`.
Use the event entity in Home Assistant automations. Initial connection and
reconnect snapshots do not generate events; disabled buttons are unavailable.
No MQTT broker or button polling is required. Single-, double- and long-press
gesture events remain MQTT-only in firmware 3.0.1; direct gesture delivery would
require a firmware extension.

The direct clock configuration endpoint and button messages were verified against
[3.0.1 API source](https://github.com/pixelit-project/PixelIt/blob/3.0.1/src/Api.cpp),
[configuration](https://github.com/pixelit-project/PixelIt/blob/3.0.1/src/Configuration.cpp)
and [button handling](https://github.com/pixelit-project/PixelIt/blob/3.0.1/src/Buttons.cpp).
These entities require an integration version containing the native controls;
updating device firmware alone does not add them to the custom integration.

### Installation

1. In HACS, add `https://github.com/pixelit-project/ha-pixelit` as a **custom repository**, with type **Integration**, and install PixelIt.
2. Restart Home Assistant.
3. Open **Settings > Devices & services > Add integration > PixelIt**.
4. Enter the PixelIt IP address and matrix width and height (for example, `32` × `8`).
5. Add the PixelIt card to your dashboard and select the matching Liveview sensor. With one display, the card editor preselects its sensor.

Home Assistant must be able to reach PixelIt's WebSocket server on port **81**. MQTT and MQTT discovery are not required for this integration.

The custom integration also provides an enabled **Firmware** update entity. It
shows the installed and available firmware versions reported by the display,
without MQTT Discovery or additional polling. The update status remains unknown
until the display has completed its release check. The device's prerelease
setting determines which releases it checks. Use the entity in automations if
you want a personal notification. Installation continues through the existing
WebUI or Webflasher workflow; the entity does not install firmware.

This reporting uses fields verified in stable firmware **3.0.1**
([source](https://github.com/pixelit-project/PixelIt/blob/3.0.1/src/Sensors.cpp)).
The update entity belongs to the custom integration; firmware and integration
versions are independent. Existing MQTT update entities remain separate.


For manual installation, copy `custom_components/pixelit/` from the integration repository into Home Assistant's `config/custom_components/`, restart Home Assistant and continue with step 3.

The dashboard resource is registered automatically when resources are managed in storage mode. For YAML-managed resources, add `/pixelit/pixelit-card.js` with type `module`. New cards use `custom:pixelit-card`; see the [integration README](https://github.com/pixelit-project/ha-pixelit#configuration) for card options. To change the address or matrix dimensions later, choose **Reconfigure** on the integration entry.

### Dashboard card actions and optional controls

Choose the **Liveview** sensor as the card's `entity`. Under **Actions**, tap,
hold and double-tap can each be configured independently. Tapping defaults to
**More information** for the Liveview sensor; hold and double-tap default to
**None**. Any gesture can be disabled by choosing **None**. Use the Home Assistant
action selector for navigation, URLs, actions or custom events. Custom popups
require the corresponding popup integration and its action configuration.

For example, keep more information on tap, toggle the display on hold, and
navigate to a dashboard on double-tap. Replace the entity IDs and navigation path:

```yaml
type: custom:pixelit-card
entity: sensor.your_pixelit_liveview
tap_action:
  action: more-info
hold_action:
  action: perform-action
  perform_action: light.toggle
  target:
    entity_id: light.your_pixelit_display
double_tap_action:
  action: navigate
  navigation_path: /lovelace/display
```

Under **Display controls**, separately select the matching **Display** light.
Enable **Show power control**, **Show brightness control**, or both. Both are
hidden by default; the light selector does not replace the Liveview sensor selector.

```yaml
type: custom:pixelit-card
entity: sensor.your_pixelit_liveview
light_entity: light.your_pixelit_display
show_power: true
show_brightness: true
```

The controls use the standard Home Assistant light actions and device state
feedback. Operating them does not trigger the Liveview's configured gestures.
Unavailable lights and pending commands disable the controls; command errors are
shown in the card. Brightness is sent when the slider is released, turns the
display on, and may subsequently be adjusted by automatic brightness if enabled.
No additional polling or firmware changes are required by these card options.

### Display control and actions

Use the integration's **Display** light entity for power and brightness. In **Developer tools > Actions**, select a PixelIt action and choose your display. The action forms provide text, color and optional gallery icon controls; screen JSON is not required. The upcoming integration update groups color and font settings under **Text appearance**, animation settings under **Icon animation**, and the effect and its Gallery image under **Transition**.

For YAML automations, replace `light.your_pixelit_display` with the entity created by this integration. This example shows a message until another command replaces it and stops an active playlist:

```yaml
action: pixelit.show_message
target:
  entity_id: light.your_pixelit_display
data:
  message: "Hello Home Assistant"
  color: "#00FF00"
  large_font: false
```

With an integration version that includes **Scroll speed**, set it under
**Text appearance** for messages, saved screens and alerts. In YAML, add
`scroll_delay: 40` to the example above. The setting accepts whole milliseconds
per pixel step (10–10,000). Lower values scroll faster. Leave the field blank
to use the display's default scroll speed.

For an animated Gallery icon, add `icon: 42` (replace 42 with your Gallery ID).
In the icon animation settings, `icon_animation_delay` sets milliseconds between frames
(default 100), `icon_rubberbanding: true` plays forwards and backwards (default
false), and `icon_limit_loops` limits playback to a positive number of loops
(default 0, repeating indefinitely). The loop limit accepts integers up to
2,147,483,647. These options also work for saved screens and alerts, have no effect
on static icons, and do not change screen or alert duration. In an advanced
`bitmapAnimation` object, the corresponding firmware fields are `animationDelay`,
`rubberbanding` and `limitLoops`.

With firmware **3.2.0-beta.1 or newer** and a version of the integration that
includes **Gradient cycle**, set it under **Text appearance** to animate a
gradient or rainbow. In YAML, use `gradient_cycle_ms` with a whole number from
250 to 60000. For example, add `rainbow: true`, `gradient_direction: left_to_right`
and `gradient_cycle_ms: 2400` to the message above for a 2.4-second rainbow cycle.
The same option is available for alerts and saved screens.
See the [screen API reference](api.html#moving-gradients-and-rainbows).

For a temporary notification, use `pixelit.show_alert` instead:

```yaml
action: pixelit.show_alert
target:
  entity_id: light.your_pixelit_display
data:
  message: "Washing machine finished"
  duration: 10
  color: "#00FF00"
```

After ten seconds, the integration resumes its playlist or restores its last managed content. If neither exists, it returns to the clock. Home Assistant must keep running for this automatic return; content sent by another controller cannot be restored automatically. Optional gallery icons require internet access to download their bitmap data.

| Action | Purpose |
| :--- | :--- |
| `pixelit.set_screen` | Save a named screen with a message or clock and a display duration. |
| `pixelit.set_playlist` | Start rotation through saved screen names supplied in `screens`. |
| `pixelit.show_screen` | Show a saved screen by `name` and stop rotation. |
| `pixelit.stop_playlist` | Stop rotation and leave the current content visible. |

Saved screens and playlists survive a Home Assistant restart. Rotation pauses while the display is off or disconnected. See the [integration examples](https://github.com/pixelit-project/ha-pixelit#rotate-between-displays) for a complete playlist setup and the [technical reference](https://github.com/pixelit-project/ha-pixelit/blob/main/docs/technical-reference.md) for advanced options.

MQTT can remain enabled, but its discovered entities are separate. Avoid running playlists from Home Assistant and Node-RED on the same display simultaneously.

<a id="bar-color-effects-unreleased"></a>

### Bar color effects

Use the [PixelIt 3.2.0-rc.1 release candidate](https://github.com/pixelit-project/PixelIt/releases/tag/3.2.0-rc.1)
with [version 2.5.2 of the custom integration](https://github.com/pixelit-project/ha-pixelit/releases/tag/v2.5.2).
In **Developer tools > Actions**, open **Bar
effects** and enter a YAML list in **Bars (YAML)**. Each bar can have a solid
color, a gradient or a rainbow, an optional color cycle and individual LED
colors.

Use `pixelit.show_message` for text with bars that should stay on the display
until the next command. It stops the active HA playlist. Use `pixelit.show_alert`
for a temporary display with `duration` in seconds (default 10). HA then resumes
its playlist or restores its last managed content. Use `pixelit.set_screen` to
save bars in a named screen. Alerts and saved screens can contain bars alone.
When combining bars with text, set `scroll: "off"` to keep the bars visible.

```yaml
action: pixelit.show_alert
target:
  entity_id: light.your_pixelit_display
data:
  duration: 10
  bars:
    - position: {x: 0, y: 7, x2: 31, y2: 7}
      color: "#00AAFF"
      gradient_end: "#FF0088"
      gradient_direction: left_to_right
      gradient_cycle_ms: 2400
      pixel_colors: [null, "#FFFFFF"]
```

Set `rainbow: true` to use rainbow colors. Leave `gradient_direction` unset
to color from the start to the end of the line, or choose one of the same
eight directions as for text. Leave `gradient_cycle_ms` unset for static
colors, or enter a whole number from 250 to 60000. `pixel_colors` supports up
to 64 positions per bar, with `null` keeping the regular color at that position.
A screen can contain up to 32 bars, subject to the display's payload budget.

**Advanced > Screen** also accepts a firmware-format `bar` object or `bars` array.
See the [bar API fields](api.html#bar-color-effects).

### Upgrading from PixelIt Liveview

The previous `pixelit_liveview` integration requires a manual migration to the `pixelit` domain. Note your host, dimensions and entity IDs before removing the old entry and component. Install the new integration, restart Home Assistant, add PixelIt again and reassign entities in cards and automations. Update message actions to `pixelit.show_message`. Follow the [upstream migration instructions](https://github.com/pixelit-project/ha-pixelit#upgrading-from-pixelit-liveview), including dashboard resource changes.

### Troubleshooting the custom integration

- **Cannot connect:** Check the configured IP address and that Home Assistant can reach port 81 on the display. MQTT broker settings do not affect this connection.
- **Card is empty or shows the wrong display:** Check its selected Liveview sensor and the dashboard resource URL, especially after migrating from PixelIt Liveview.
- **Content changes unexpectedly:** Check for another controller or playlist writing to the same display.

The sections below describe the alternative built-in MQTT connection. Its discovery configuration is independent of the custom integration.

## Setup

These steps use Home Assistant's built-in MQTT integration.

1. Set up an MQTT broker reachable by both Home Assistant and PixelIt. See Home Assistant's [broker setup instructions](https://www.home-assistant.io/integrations/mqtt/#setting-up-a-broker).
2. In Home Assistant, open **Settings > Devices & services**, add **MQTT**, and connect it to that broker. Keep MQTT discovery enabled with the discovery prefix `homeassistant`; PixelIt 3.0.0 uses this fixed discovery prefix.
3. Open the PixelIt [Webinterface](webinterface.html#options). Under **Options > MQTT**, enable MQTT and enter the broker address, port and credentials. Use an address reachable from PixelIt, not `localhost`.
4. Enable Home Assistant discovery (`mqttHAdiscoverable`); it always enables per-device topics in 3.0.0, even if `mqttUseDeviceTopic` was disabled. Give each PixelIt a unique hostname. The default master topic is `pixelit/`, including the trailing slash.
5. Save the settings and let PixelIt restart. On its MQTT connection, it publishes retained discovery messages under `homeassistant/`.
6. Open the MQTT integration's device list in Home Assistant and find your PixelIt. Check the entities created for it before using them in automations; entity IDs depend on your installation.

Discovery and per-device topics are enabled by default in firmware 3.0.0, but MQTT itself must be enabled and configured.

## Discovered entities

The firmware advertises the following entities. Sensor availability depends on the installed hardware and on Home Assistant accepting the discovery payload.

| Entity | Purpose / condition |
| :--- | :--- |
| LED Matrix (light) | Display on/off and brightness. Turning it off leaves the device connected. |
| Automatic brightness | Enable or disable ambient-light brightness control at runtime. |
| Display text, Text color, Text color picker | Prepare a message and choose a HEX/RGB color without interrupting the screen. |
| Text font size, alignment and scrolling | Small/Large; Centered/Left; Auto/Always/Off. |
| Show text | Display the prepared message and wake the matrix; respects an active forced screen. |
| Automatic clock, Clock fallback delay | Persist clock fallback settings; delay is 1–86400 seconds. |
| Firmware | Installed/latest version and release link; read-only, with no install command. |
| Illuminance and installed environmental sensors | Hardware-dependent readings. Temperature discovery follows the configured unit; BME680 gas is resistance in kΩ, not VOC concentration. |
| Button binary sensors and events | Pressed/released state plus gesture events for each enabled button. |
| Diagnostic sensors | WLAN information, uptime (seconds), free heap (bytes) and restart reason; initially disabled. |

### Prepare and show text

Set **Display text**, **Text color** or the native color picker, **Text font size**, **Text alignment** and **Text scrolling**, then press **Show text**. Editing a field stages the next message while the current animation continues. Defaults are white, small font, centered alignment and automatic scrolling. Text is limited to 255 UTF-8 bytes. Prepared text/options are runtime values, reset on reboot and do not write flash. Automatic brightness can override manual brightness.

For MQTT clients, publish plain UTF-8 values to `<MasterTopic>/<hostname>/setTextOptions/text`, `/color`, `/font`, `/alignment` or `/scroll`, and send literal `PRESS` to `<MasterTopic>/<hostname>/showText`. Use literal UTF-8 for umlauts; combined JSON updates do not decode `\uXXXX` escapes. Do not retain commands. `setText` still displays plain text immediately using current options.

### Button events

Event types are `press`, `release`, `single_press`, `double_press` and `long_press`. Buttons are debounced for 30 ms; single clicks wait for the 350 ms double-click window, and a hold of 800 ms produces one long-press event. Local button actions still run on each debounced press. Events are not retained. Filter an event entity's `event_type` attribute; avoid reacting to both `press` and `single_press` unless two actions are intended.

### Availability and migration from 2.x

Discovery always uses `<MasterTopic>/<hostname>/` for commands, status and availability. Each display needs a unique hostname. Existing entity IDs are preserved; discovery and current states are republished after MQTT reconnect, Home Assistant's `homeassistant/status = online` message and configuration updates. Disabled sensors/buttons or discovery remove their retained configurations.

**Breaking change:** if device topics were previously disabled, change automations using the master availability topic to `<MasterTopic>/<hostname>/state`. The payloads are `connected` and `disconnected`; the broker's Last Will now reaches the same device availability topic. Master-topic screen commands still reach all devices sharing that prefix.

The stale-availability, humidity unique-ID and gas-discovery issues from 2.6.0 have been corrected. If old entities remain after upgrading, let discovery republish, inspect retained discovery messages and remove only confirmed obsolete manual/duplicate entities. See [MQTT publishing intervals](api.html#mqtt-publishing-intervals) for sensor update modes.

## Send a screen

With master topic `pixelit/`, hostname `PixelIt` and per-device topics enabled, publish to `pixelit/PixelIt/setScreen`. Replace this topic in every example with your actual prefix and hostname, including capitalization.

The master topic `pixelit/setScreen` still reaches **all** devices subscribed to that prefix, even when per-device topics are enabled. Use the device topic when targeting one display.

In **Developer tools > Actions**, switch to YAML mode and run these actions separately, in order.

First wake the display:

```yaml
action: mqtt.publish
data:
  topic: pixelit/PixelIt/setScreen
  payload: '{"sleepMode":false}'
  qos: 0
  retain: false
```

Then send the text:

```yaml
action: mqtt.publish
data:
  topic: pixelit/PixelIt/setScreen
  payload: '{"text":{"textString":"Hello Home Assistant","bigFont":false,"scrollText":"auto","hexColor":"#FFFFFF","position":{"x":0,"y":1}}}'
  qos: 0
  retain: false
```

Send `sleepMode` separately from screen content. In firmware 3.0.0, a payload containing `sleepMode` skips screen rendering; waking can also restore the previous screen and return before processing other fields. Leave commands unretained so the broker does not replay an old screen whenever PixelIt reconnects.

## Automation example

Create an automation, open its YAML editor and paste this example. It wakes the display at 08:00, shows a message for ten seconds, then selects the internal clock. Adjust the time, text and all three topics. The final clock command replaces the message; this example does not restore the previously displayed screen.

```yaml
alias: PixelIt morning message
description: Show a message, then return to the clock.
triggers:
  - trigger: time
    at: "08:00:00"
conditions: []
actions:
  - action: mqtt.publish
    data:
      topic: pixelit/PixelIt/setScreen
      payload: '{"sleepMode":false}'
      retain: false
  - action: mqtt.publish
    data:
      topic: pixelit/PixelIt/setScreen
      payload: '{"text":{"textString":"Good morning!","bigFont":false,"scrollText":"auto","hexColor":"#FFFFFF","position":{"x":0,"y":1}}}'
      retain: false
  - delay: "00:00:10"
  - action: mqtt.publish
    data:
      topic: pixelit/PixelIt/setScreen
      payload: '{"clock":{}}'
      retain: false
mode: single
```

An active forced screen can temporarily block normal MQTT screen commands. Automatic clock fallback or another controller can also replace your message. Check those settings if content changes earlier than expected. See the [screen API](api.html#screen) for bitmaps, colors, clock options and other payloads.

## Troubleshooting

- **No device appears:** Check that both clients use the same broker, credentials and permitted topics. Home Assistant must use the `homeassistant` discovery prefix. Restart PixelIt to republish discovery after correcting settings.
- **Only some entities appear:** Check installed/enabled hardware, disabled diagnostic entities and the firmware limitations above. Inspect Home Assistant's MQTT logs for rejected discovery messages.
- **No text appears:** Verify the exact hostname and prefix, enable per-device topics, wake the display in a separate message, and check for an active forced screen. Subscribe to `pixelit/PixelIt/#` in the MQTT integration to inspect messages, adapting the prefix and hostname.
- **State is missing or stale:** Inspect the device's `matrixinfo`, `sensor` and `luxsensor` topics. To request fresh matrix information, publish `{"request":true}` to `pixelit/PixelIt/getMatrixinfo`. Firmware 3.0.0 rejects empty query payloads and `{}`. See [MQTT API](api.html#mqtt).

## Sources

- [PixelIt custom integration: installation, configuration, actions and migration](https://github.com/pixelit-project/ha-pixelit)
- [Integration source verified at commit 2539781](https://github.com/pixelit-project/ha-pixelit/tree/2539781261fa23071f65324257d48a48baba0fae/custom_components/pixelit)

- [PixelIt 3.0.0 release notes](https://github.com/pixelit-project/PixelIt/releases/tag/3.0.0)
- [Firmware source used for 3.0.0 preparation](https://github.com/pixelit-project/PixelIt/tree/d2d7f2fecf9987fddebb61bb978dc6b153a1178b): `src/Api.cpp`, `src/Mqtt.cpp`, `src/HAText.cpp` and the Home Assistant discovery helpers in `include/`.
- [Home Assistant MQTT documentation](https://www.home-assistant.io/integrations/mqtt/)
