# HASKE remote firmware updates

This is the update repository for HASKE ATS ESP32 and ESP8266 controllers.

## First installation (once per controller)

Install the matching HASKE 2.4.0 sketch by USB first. Older programs cannot receive
this update remotely because they do not contain the GitHub updater.
Install WiFiManager and ArduinoJson 7 through Arduino Library Manager.

- ESP8266: use your existing board/flash settings, with enough free sketch space
  for a second application image. Do not erase flash or upload a filesystem image.
- ESP32: use **classic ESP32**, with an OTA-capable partition scheme (two app
  slots). Keep the existing partition layout so EEPROM, Wi-Fi details, device key
  and LittleFS are preserved. No OTA / Huge APP partition schemes are unsuitable.
- ESP32-S2, S3, C3 and other variants need their own firmware and update channel;
  do not use the classic ESP32 file on them.

Power-cycle one test controller and confirm its switches and counters survive
before installing this program on the rest of the fleet.

## Publish a new version

1. Increase **both** `FIRMWARE` and `OTA_VERSION` in the matching sketch, e.g.
   `haske-esp32-2.5.0` and `2.5.0`. Keep the updater in every future version.
2. In Arduino IDE choose **Sketch → Export Compiled Binary**. Use the application
   `.bin`, not a merged/full-flash, bootloader, partitions or filesystem `.bin`.
3. Upload it on the repository's **main** branch as `firmware/esp32.bin` or
   `firmware/esp8266.bin`. These are two different builds; one file cannot serve
   both boards. You can upload either board independently.
4. Open **Actions → Publish HASKE firmware** and wait for a green result.
   The workflow validates the file and publishes a version/size/MD5 manifest and
   an immutable image for that board. Failed validation publishes nothing.
5. Online controllers running the updater check after 3–8 minutes at startup,
   then every 60–65 minutes. They install only newer matching versions and restart.
   Offline controllers catch up after reconnecting. Raw GitHub caching can add a
   few minutes. Uploading the same version again does not reinstall it.

Keep the repository public and GitHub Actions enabled with read/write workflow
permissions. No GitHub password/token belongs in a firmware file. Protect access
to this repository: anyone who can publish to main can deploy firmware to the fleet.

## Safety and verification

Firmware downloads verify HTTPS certificates and check the expected MD5/size;
MD5 is an integrity check, not a digital signature. Trust rests on HTTPS and
repository write access. Only application flash is updated; saved relay states,
runtime counters and device settings are retained with the same flash layout.
Relays are not deliberately changed during download. Restart still has a brief
GPIO startup transition; this is not a guarantee of uninterrupted load control.
Maintain hardware interlocks and stable power, and test a release before uploading
it here because publishing starts an automatic fleet rollout.

Interrupted downloads or invalid images are not activated. ESP8266 needs stable
power during its boot-time copy; it does not offer ESP32-style dual-slot rollback.
There is no automatic recovery from firmware that successfully flashes but has a
runtime bug. Keep USB recovery available.

After reboot, **Device Management** in the HASKE app shows the new firmware version
when the controller sends telemetry. A successful Actions job only means the file
was published; it does not mean every device has installed it.

Do not edit generated `firmware/<board>/manifest.json` files or remove immutable
images still referenced by a manifest. To roll back intentionally, publish the
known-good source as a **higher** version; older version numbers are ignored.