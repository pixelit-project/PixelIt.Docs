---
sidebarDepth: 2
---

# Tools

The screenshot uses the WebUI demo with sample data; see the [screenshot source note](webinterface.html#demo).

## Pixel Creator

Use the [Pixel Creator](https://pixelit-project.github.io/PixelIt/webui/#/creator) to draw pixel art and publish it to the shared Pixel Gallery. Choose an 8×8 or 32×8 canvas for images and animations. The firmware animation limits still apply; see [Bitmap Animation](api.html#bitmap-animation).

The animation editor supports frame reordering, adjustable preview timing, onion skin and playback controls. Drawing tools, undo/redo and bitmap input validation help you edit images. Separate local drafts are recovered for both canvas sizes.

![Pixel Creator with drawing tools and animation controls](/webinterface_2_6_creator.jpg)

## Pixel Gallery

Browse shared pixel art in the [Pixel Gallery](https://pixelit-project.github.io/PixelIt/webui/#/gallery). The gallery and ID lookups require access to the external bitmap service. Firmware screen commands use RGB565 arrays; integrations resolve gallery IDs before sending those arrays to the device.

Use Pixel Gallery IDs in the [Bitmap Node](nodered.html#bitmap), [Bitmap Animation Node](nodered.html#bitmap-animation) or [ioBroker adapter](iobroker.html).

The gallery loads more entries as you scroll and reuses loaded data when reopened. Animations pause outside the visible area or when the browser tab is hidden.

Filter the gallery by animations and bitmap dimensions, or sort by name, ID or community rating. The browser remembers filters and sort order. Open the star control on a card to rate it. Ratings require a compatible gallery service. Device compatibility filtering uses the connected display's advertised dimensions and animation budgets. **Also show images incompatible with this device** reveals excluded entries with an explanation and a disabled Send button. Cards show dimensions and frame counts; invalid data is distinguished from content exceeding the device limits. Sending requires a connected device and fresh device information. Frames are never silently trimmed.

Open gallery details to copy an icon ID or **Copy RGB565 data**. Copying also works on device-hosted HTTP pages through the clipboard fallback. Successful Creator uploads refresh the gallery cache on the next visit. Upload errors leave the drawing available for correction.

Use the flag button to report an icon. Select a reason and optionally add details; **Other reason** requires details. Reports go to the gallery service for moderator review and do not immediately delete an icon. Gallery publishing and reporting are disabled in demo mode.

If loading fails, check access to the gallery service and retry. A gallery-service failure does not prevent local text screens or inline bitmap arrays from working.

## JSON Designer

Open **JSON Designer** to build a screen with text, bitmaps, a bitmap animation, a clock, lines or a transition. Use the matrix preview to check placement. Text and lines support [color effects](api.html#gradients-rainbow-and-character-colors). Load artwork by Pixel Gallery ID, or provide RGB565 data directly. Gallery ID lookup requires access to the gallery service. The browser saves your draft locally.

Use **Edit JSON** and **Apply JSON** to update the screen from its generated JSON. With **Copy JSON**, choose a plain screen object for HTTP or MQTT, or a WebSocket command to include a hold duration. See [forced screens](api.html#forced-screens) for duration behavior. Connect a PixelIt to test the screen on the physical matrix.

## Flow Gallery (beta)

Use **Flow Gallery** to browse shared PixelIt screens and flows. A universal screen can be sent to a compatible connected device or exported for Node-RED or Home Assistant. For a complete Node-RED flow, import the JSON in Node-RED and configure the required nodes, devices and credentials before deploying. For a complete Home Assistant automation, paste the YAML into the automation editor and replace the example entities with your own. Review any shared automation before enabling it.

To contribute, choose **Add screen or flow**. Paste a PixelIt screen, a supported alert or a complete Node-RED export or Home Assistant automation. Complete flows can include an optional PNG, JPEG or WebP preview, or example PixelIt screen JSON. Native entries that offer an image field can also include a custom preview. Remove credentials and private details before sharing. Browsing and contributing require a compatible gallery service.
