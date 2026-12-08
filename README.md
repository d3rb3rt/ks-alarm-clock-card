# Alarm Clock Card

A native dashboard card for [Kiosk Satellite](https://github.com/jxlarrea/kiosk-satellite) on a small bedside clock (built for the Xiaomi Smart Clock, 533 × 320). It shows the date, the weather, the time and the clock's alarms as pills. Tapping an alarm time opens a menu to skip it or change it once; tapping a pill turns the alarm on or off, holding it opens the editor.

The plugin has no code: only a manifest and JSON files under `assets/`.

- **Card** `Wecker-Uhr` (`plugin:alarm-clock-card/alarm-clock`)
- **Dashboard template** `Wecker-Seite`: one view with the card, margins 0

Needs Kiosk Satellite 2026.12.3 or later.

## Card settings

| Setting | What it is |
| --- | --- |
| Wetter | A `weather` entity |
| Wecker-Sensor | The alarm sensor of this clock (see below) |
| Schlummern bis | Optional: Kiosk Satellite's *Alarm snoozed until* sensor of this clock. Empty: no snooze indicator |

## Home Assistant side

The card reads and changes the alarms through Home Assistant. It needs, per clock `<clock>`:

- an alarm sensor with the attributes `clock` (the name `<clock>`), `alarms`, `overrides`, `holiday`, `snooze_minutes`, `rows`, `rows_compact`, `menus` and `marks`, filled from the clock's Remote Admin,
- the helpers `input_boolean.ks_alarm_*_<clock>`, `input_select.ks_alarm_*_<clock>`, `input_text.ks_wecker_datum_<clock>` and `input_text.ks_wecker_name_<clock>`,
- the scripts `script.ks_alarm_*`, which take `clock` as a field,
- `sensor.wecker_wetter` for the forecast popup.

These are not packaged yet.

## Development

The card is generated: edit `tools/build_card.py`, then

```sh
python3 tools/build_card.py   # writes assets/cards/alarm-clock.json
python3 tools/test.py         # checks manifest and assets, and that the card is up to date
python3 tools/build.py        # dist/alarm-clock-card-<version>.zip
```

A push to `main` with a new `version` in `kiosk-satellite-plugin.json` creates the release.

Every entity ID the card builds from the clock name must stay valid while the alarm sensor has not loaded yet (the name is empty then): Home Assistant rejects the whole subscription of a card if one ID is invalid.

## License

MIT
