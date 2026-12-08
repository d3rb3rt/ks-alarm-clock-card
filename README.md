# Bedside Clock

Native dashboard cards for [Kiosk Satellite](https://github.com/jxlarrea/kiosk-satellite) on a small bedside clock (built for the Xiaomi Smart Clock, 533 × 320). The alarm card shows the date, the weather, the time and the clock's alarms as pills. Tapping an alarm time opens a menu to skip it or change it once; tapping a pill turns the alarm on or off, holding it opens the editor.

The plugin has no code: only a manifest and JSON files under `assets/`.

- **Card** `Wecker-Uhr` (`plugin:alarm-clock-card/alarm-clock`)
- **Card** `Musik` (`plugin:alarm-clock-card/music`)
- **Card** `Aktionen` (`plugin:alarm-clock-card/actions`)
- **Dashboard template** `Wecker-Seite`: one view with the card, margins 0

Needs Kiosk Satellite 2026.12.3 or later.

## Wecker-Uhr: settings

| Setting | What it is |
| --- | --- |
| Wetter | A `weather` entity |
| Wecker-Sensor | The alarm sensor of this clock (see below) |
| Schlummern bis | Optional: Kiosk Satellite's *Alarm snoozed until* sensor of this clock. Empty: no snooze indicator |

## Musik

Two big picture buttons (each starts a script or scene), a line with artist, title and volume, and six buttons: previous, play/pause, next, volume down, volume up and mute. Works with any `media_player`, no Home Assistant setup needed.

| Setting | What it is |
| --- | --- |
| Player | The `media_player` the buttons control |
| Lautstärke-Schritt (%) | Volume change per tap, 1 by default |
| Taste 1/2: Skript oder Szene | What the picture button starts. Without it the button is hidden |
| Taste 1/2: Name, Bild (URL), Bild einpassen, Hintergrund | Label, picture, how the picture fits and the color behind it |
| Stumm: Lautsprecher, Name | Up to 8 speakers the mute button mutes together (or unmutes when all are muted). Without speakers the button is hidden |

## Aktionen

Left a big *lights off* button, red while one of its lights is on; right a blind with up, stop and down, a position slider and the position in %. Works with any lights and `cover`, no Home Assistant setup needed.

| Setting | What it is |
| --- | --- |
| Licht aus: Lampen, Name | Up to 16 lights the button turns off. Without lights the button is hidden |
| Rollo, Rollo: Name | The `cover` and its label (the entity's name by default). Without a cover that part is hidden |

## Home Assistant side (Wecker-Uhr)

The card reads and changes the alarms through Home Assistant. It needs, per clock `<clock>`:

- an alarm sensor with the attributes `clock` (the name `<clock>`), `alarms`, `overrides`, `holiday`, `snooze_minutes`, `rows`, `rows_compact`, `menus` and `marks`, filled from the clock's Remote Admin,
- the helpers `input_boolean.ks_alarm_*_<clock>`, `input_select.ks_alarm_*_<clock>`, `input_text.ks_wecker_datum_<clock>` and `input_text.ks_wecker_name_<clock>`,
- the scripts `script.ks_alarm_*`, which take `clock` as a field,
- `sensor.wecker_wetter` for the forecast popup.

These are not packaged yet.

## Development

The cards are generated: edit `tools/build_card.py`, `tools/build_music.py` or `tools/build_actions.py` (list helpers in `tools/ks_expr.py`), then

```sh
python3 tools/build_card.py   # writes assets/cards/alarm-clock.json
python3 tools/build_music.py  # writes assets/cards/music.json and its settings in the manifest
python3 tools/build_actions.py # writes assets/cards/actions.json and its settings in the manifest
python3 tools/test.py         # checks manifest and assets, and that the card is up to date
python3 tools/build.py        # dist/alarm-clock-card-<version>.zip
```

A push to `main` with a new `version` in `kiosk-satellite-plugin.json` creates the release.

Every entity ID the card builds from the clock name must stay valid while the alarm sensor has not loaded yet (the name is empty then): Home Assistant rejects the whole subscription of a card if one ID is invalid.

## License

MIT
