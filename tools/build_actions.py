#!/usr/bin/env python3
"""Generates assets/cards/actions.json: the actions card of the clock.

Layout (like the clock's HTML actions page): left a big "lights off" button for a list of lights,
red while one of them is on; right the cover (blind) with a position slider and up, stop and down.
Lights and cover are card settings.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ks_expr as X  # noqa: E402

MAX_LIGHTS = 16
BTN_BG = "rgba(255,255,255,0.09)"
RED = "#e5534b"

ANY_ON = X.any_of("lights", MAX_LIGHTS, "state({e}) == 'on'")
POS = "(entity.attributes.current_position ?? 0)"


def ui(key, name, typ, **extra):
    d = {"key": key, "type": typ, "name": name}
    d.update(extra)
    return d


lights = {
    "type": "box", "flex": 2, "radius": 14, "fill": BTN_BG, "align": "center",
    "visible": "=len(config.lights ?? []) > 0",
    "tap": {"action": "perform-action", "perform_action": "light.turn_off",
            "target": {"entity_id": "=" + X.ids("lights", MAX_LIGHTS)}},
    "child": {"type": "column", "align": "center", "gap": 10, "children": [
        {"type": "icon", "icon": "mdi:lightbulb-off-outline", "size": 52,
         "color": "=%s ? '%s' : skin.text" % (ANY_ON, RED)},
        {"type": "text", "text": "=config.lights_name ?? 'Licht aus'", "size": 16}]}}


def cover_btn(icon, service):
    return {"type": "box", "flex": 1, "radius": 12, "fill": BTN_BG, "align": "center",
            "tap": {"action": "perform-action", "perform_action": "cover." + service,
                    "target": {"entity_id": "=entity.id"}},
            "child": {"type": "icon", "icon": icon, "size": 30, "color": "#e8e8e8"}}


cover = {
    "type": "box", "flex": 3, "radius": 14, "fill": BTN_BG, "padding": 10,
    "visible": "=entity != null && entity.domain == 'cover'",
    "child": {"type": "row", "fill": True, "gap": 12, "children": [
        # "width" only works on a box, so the button column sits in one.
        {"type": "box", "width": 76, "child": {"type": "column", "fill": True, "gap": 8, "children": [
            cover_btn("mdi:arrow-up", "open_cover"),
            cover_btn("mdi:stop", "stop_cover"),
            cover_btn("mdi:arrow-down", "close_cover")]}},
        {"type": "column", "flex": 1, "align": "center", "gap": 6, "children": [
            {"type": "text", "text": "=config.cover_name ?? entity.name", "size": 15, "color": "skin.muted",
             "max_lines": 1},
            {"type": "row", "gap": 14, "align": "center", "children": [
                {"type": "icon", "size": 44, "color": "#e8e8e8",
                 "icon": "=%s >= 99 ? 'mdi:window-shutter-open' : 'mdi:window-shutter'" % POS},
                {"type": "box", "width": 64, "height": 170, "child":
                    {"type": "slider", "direction": "up", "value": "=" + POS, "min": 0, "max": 100, "step": 1,
                     "height": 170, "radius": 12, "color": "#9db4cc", "track": "rgba(255,255,255,0.12)",
                     "on_change": {"action": "perform-action", "perform_action": "cover.set_cover_position",
                                   "target": {"entity_id": "=entity.id"}, "data": {"position": "=value"}}}}]},
            {"type": "text", "text": "=round(%s) + ' %%'" % POS, "size": 15, "color": "skin.muted"}]}]}}

root = {"type": "row", "tap": {"action": "none"}, "children": [
    {"type": "spacer", "size": 12},
    {"type": "column", "flex": 1, "children": [
        {"type": "spacer", "size": 6},
        {"type": "row", "flex": 1, "fill": True, "gap": 8, "children": [lights, cover]},
        {"type": "spacer", "size": 8}]},
    {"type": "spacer", "size": 12}]}

SETTINGS = [ui("lights", "Licht aus: Lampen", "entities"),
            ui("lights_name", "Licht aus: Name", "text", default="Licht aus"),
            ui("entity", "Rollo", "entity", domains=["cover"]),
            ui("cover_name", "Rollo: Name", "text", placeholder="Von der Entität")]

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "..", "assets", "cards", "actions.json"), "w") as f:
        json.dump(root, f, separators=(",", ":"), ensure_ascii=False)
        f.write("\n")
    mpath = os.path.join(here, "..", "kiosk-satellite-plugin.json")
    manifest = json.load(open(mpath))
    card = next(c for c in manifest["dashboard"]["cards"] if c["key"] == "actions")
    card["settings"] = SETTINGS
    with open(mpath, "w") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
        f.write("\n")
