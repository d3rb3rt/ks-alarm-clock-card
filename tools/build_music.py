#!/usr/bin/env python3
"""Generates assets/cards/music.json: the music card of the clock.

Layout (like the clock's HTML music page): two big picture buttons (a script or scene each),
a line with artist - title and the volume, and a row of six buttons:
previous, play/pause, next, volume down, volume up, mute other speakers.
Everything that belongs to one setup (player, scripts, pictures, speakers to mute) is a card setting.
"""
import json
import os

MAX_MUTE = 8   # speakers the mute button can handle (settings list "mute")
BTN_BG = "rgba(255,255,255,0.09)"


def ui(key, name, typ, **extra):
    d = {"key": key, "type": typ, "name": name}
    d.update(extra)
    return d


# --- expressions -------------------------------------------------------------
VOL = "(entity.attributes.volume_level ?? 0)"
STEP = "(config.step ?? 1)"
ARTIST = "(entity.attributes.media_artist ?? '')"
TITLE = "(entity.attributes.media_title ?? '')"
SONG = "(%s != '' && %s != '' ? %s + ' - ' + %s : %s + %s)" % (ARTIST, TITLE, ARTIST, TITLE, ARTIST, TITLE)
INFO = "=" + SONG + " + (%s != '' ? '  |  ' : '') + (entity.attributes.volume_level != null ? round(%s * 100) + ' %%' : '')" % (SONG, VOL)


def mute_id(i):
    return "config.mute[%d].entity" % i


def guarded(i, expr):
    # Only read entry i when the list has it: an expression that fails gives null, and an ID read
    # from a missing entry must not reach the subscription.
    return "(len(config.mute ?? []) > %d ? %s : false)" % (i, expr)


# Comma separated IDs of the speakers to mute ("a,b,c"); Home Assistant takes that as entity_id.
MUTE_IDS = "=" + " + ".join(
    ["(len(config.mute ?? []) > 0 ? %s : '')" % mute_id(0)]
    + ["(len(config.mute ?? []) > %d ? ',' + %s : '')" % (i, mute_id(i)) for i in range(1, MAX_MUTE)])
# Mute when at least one available speaker is still loud, else unmute all.
ANY_LOUD = "(" + " || ".join(
    guarded(i, "(state(%s) != 'unavailable' && attr(%s, 'is_volume_muted') != true)" % (mute_id(i), mute_id(i)))
    for i in range(MAX_MUTE)) + ")"


# --- blocks ------------------------------------------------------------------
def pic_button(n):
    c = "config.b%d" % n
    return {
        "type": "box", "flex": 1, "radius": 14, "clip": True,
        "fill": "=%s_color ?? 'rgba(255,255,255,0.09)'" % c,
        "visible": "=%s_entity != null" % c,
        "tap": {"action": "perform-action", "perform_action": "homeassistant.turn_on",
                "target": {"entity_id": "=%s_entity" % c}},
        "child": {"type": "stack", "children": [
            {"type": "image", "src": "=%s_image" % c, "fit": "=%s_fit ?? 'cover'" % c,
             "position": {"left": 0, "top": 0, "right": 0, "bottom": 0},
             "visible": "=(%s_image ?? '') != ''" % c},
            {"type": "box", "visible": "=(%s_name ?? '') != ''" % c,
             "fill": "rgba(0,0,0,0.45)",
             "position": {"left": 0, "right": 0, "bottom": 0}, "padding": 8,
             "child": {"type": "text", "text": "=%s_name" % c, "size": 18, "weight": "medium",
                       "color": "#ffffff", "align": "center"}}]}}


def ctrl(icon, tap, label=None, color="#e8e8e8"):
    content = {"type": "icon", "icon": icon, "size": 30, "color": color}
    if label:
        content = {"type": "column", "align": "center", "gap": 2, "children": [
            {"type": "icon", "icon": icon, "size": 28, "color": color},
            {"type": "text", "text": label, "size": 13, "color": "skin.muted"}]}
    return {"type": "box", "flex": 1, "height": 72, "radius": 14, "fill": BTN_BG, "align": "center",
            "tap": tap, "child": content}


def media(service):
    return {"action": "perform-action", "perform_action": "media_player." + service,
            "target": {"entity_id": "=entity.id"}}


def volume(sign):
    return {"action": "perform-action", "perform_action": "media_player.volume_set",
            "target": {"entity_id": "=entity.id"},
            "data": {"volume_level": "=clamp((round(%s * 100) %s %s) / 100, 0, 1)" % (VOL, sign, STEP)}}


mute = ctrl("=%s ? 'mdi:volume-off' : 'mdi:volume-high'" % ANY_LOUD,
            {"action": "perform-action", "perform_action": "media_player.volume_mute",
             "target": {"entity_id": MUTE_IDS}, "data": {"is_volume_muted": "=" + ANY_LOUD}},
            label="=config.mute_name ?? 'Stumm'")
mute["visible"] = "=len(config.mute ?? []) > 0"

root = {"type": "column", "fill": True, "gap": 10, "tap": {"action": "none"}, "children": [
    {"type": "row", "flex": 1, "gap": 8, "children": [pic_button(1), pic_button(2)]},
    {"type": "text", "text": INFO, "size": 15, "color": "skin.muted", "max_lines": 1},
    {"type": "row", "gap": 8, "children": [
        ctrl("mdi:skip-previous", media("media_previous_track")),
        ctrl("=entity.state == 'playing' ? 'mdi:pause' : 'mdi:play'", media("media_play_pause")),
        ctrl("mdi:skip-next", media("media_next_track")),
        ctrl("mdi:minus", volume("-")),
        ctrl("mdi:plus", volume("+")),
        mute]}]}
root = {"type": "row", "tap": {"action": "none"}, "children": [
    {"type": "spacer", "size": 12},
    {"type": "column", "flex": 1, "children": [{"type": "spacer", "size": 6}, dict(root, flex=1), {"type": "spacer", "size": 8}]},
    {"type": "spacer", "size": 12}]}

SETTINGS = [ui("entity", "Player", "entity", domains=["media_player"]),
            ui("step", "Lautstärke-Schritt (%)", "number", min=1, max=10, step=1, default=1)]
for n in (1, 2):
    SETTINGS += [ui("b%d_entity" % n, "Taste %d: Skript oder Szene" % n, "entity", domains=["script", "scene"]),
                 ui("b%d_name" % n, "Taste %d: Name" % n, "text"),
                 ui("b%d_image" % n, "Taste %d: Bild (URL)" % n, "text"),
                 ui("b%d_fit" % n, "Taste %d: Bild einpassen" % n, "select", default="cover",
                    options=[{"value": "cover", "label": "Füllen"}, {"value": "contain", "label": "Ganz zeigen"}]),
                 ui("b%d_color" % n, "Taste %d: Hintergrund" % n, "color")]
SETTINGS += [ui("mute", "Stumm: Lautsprecher", "entities"),
             ui("mute_name", "Stumm: Name", "text", default="Stumm")]

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "..", "assets", "cards", "music.json"), "w") as f:
        json.dump(root, f, separators=(",", ":"), ensure_ascii=False)
        f.write("\n")
    # The card's settings live in the manifest; keep them in step with this file.
    mpath = os.path.join(here, "..", "kiosk-satellite-plugin.json")
    manifest = json.load(open(mpath))
    card = next(c for c in manifest["dashboard"]["cards"] if c["key"] == "music")
    card["settings"] = SETTINGS
    with open(mpath, "w") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
        f.write("\n")
