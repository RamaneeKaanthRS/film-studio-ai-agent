"""
planning.py — Node-based film production schedule planner.

Defines all film production departments and generates/manages node-based
schedule graphs (nodes + dependency edges) for both the Planning UI and
the AI agent.
"""
from __future__ import annotations

import re
from typing import Any

FILM_DEPARTMENTS: list[dict[str, str]] = [
    {"id": "direction", "name": "Direction", "code": "DIR", "color": "#f59e0b", "lead": "Director / 1st AD"},
    {"id": "production", "name": "Production", "code": "PROD", "color": "#fb923c", "lead": "Line Producer / UPM"},
    {"id": "camera", "name": "Camera", "code": "CAM", "color": "#38bdf8", "lead": "DOP / Camera Op"},
    {"id": "lighting", "name": "Lighting & Grip", "code": "LGT", "color": "#facc15", "lead": "Gaffer / Key Grip"},
    {"id": "sound", "name": "Sound", "code": "SND", "color": "#34d399", "lead": "Production Sound Mixer"},
    {"id": "art", "name": "Art & Set Design", "code": "ART", "color": "#a78bfa", "lead": "Production Designer"},
    {"id": "costume", "name": "Costume", "code": "CST", "color": "#f472b6", "lead": "Costume Designer"},
    {"id": "makeup", "name": "Makeup & Hair", "code": "MUH", "color": "#fb7185", "lead": "HMU Head"},
    {"id": "stunts", "name": "Stunts & Action", "code": "STN", "color": "#ef4444", "lead": "Stunt Coordinator"},
    {"id": "vfx", "name": "VFX", "code": "VFX", "color": "#818cf8", "lead": "VFX Supervisor"},
    {"id": "locations", "name": "Locations & Permits", "code": "LOC", "color": "#2dd4bf", "lead": "Locations Manager"},
    {"id": "transport", "name": "Transport & Logistics", "code": "TRN", "color": "#94a3b8", "lead": "Transport Captain"},
    {"id": "catering", "name": "Catering", "code": "CAT", "color": "#a3e635", "lead": "Unit Catering"},
    {"id": "cast", "name": "Cast & Talent", "code": "CAST", "color": "#e879f9", "lead": "2nd AD / Talent"},
    {"id": "post", "name": "Post & Dailies", "code": "POST", "color": "#60a5fa", "lead": "DIT / Editor"},
]

DEPT_BY_ID = {d["id"]: d for d in FILM_DEPARTMENTS}


def _find_day(data: dict[str, Any], prompt: str) -> dict[str, Any] | None:
    m = re.search(r"\bday\s*(\d{1,2})\b", prompt, re.IGNORECASE)
    days = data.get("days") or []
    if m:
        num = int(m.group(1))
        for d in days:
            if d.get("day") == num:
                return d
    if "today" in prompt.lower():
        today_num = (data.get("production") or {}).get("todayDay", 13)
        for d in days:
            if d.get("day") == today_num:
                return d
    if "tomorrow" in prompt.lower():
        today_num = (data.get("production") or {}).get("todayDay", 13)
        for d in days:
            if d.get("day") == today_num + 1:
                return d
    return None


def default_planning_graph(data: dict[str, Any]) -> dict[str, Any]:
    """Build a default node-based schedule plan for the current shoot day."""
    today_num = (data.get("production") or {}).get("todayDay", 13)
    return generate_node_plan(data, f"Day {today_num} full department shoot schedule")


def generate_node_plan(data: dict[str, Any], prompt: str) -> dict[str, Any]:
    """Generate a structured node-based schedule plan from a prompt."""
    clean_prompt = (prompt or "").strip() or "Full production department schedule"
    day_info = _find_day(data, clean_prompt)

    if day_info:
        day_label = f"Day {day_info['day']} ({day_info.get('date', '')})"
        call_time = day_info.get("callTime", "07:00")
        wrap_time = day_info.get("wrapTime", "19:00")
        title = f"{day_label} — Node Schedule Plan"
    else:
        day_label = "Custom Plan"
        call_time = "07:00"
        wrap_time = "19:00"
        short = clean_prompt[:44] + ("…" if len(clean_prompt) > 44 else "")
        title = f"Plan: {short}"

    lower = clean_prompt.lower()
    is_night = "night" in lower or (day_info and "night" in str(day_info.get("shift", "")).lower())
    is_stunt = "stunt" in lower or "chase" in lower or "action" in lower or "fight" in lower
    is_vfx = "vfx" in lower or "plate" in lower or "green" in lower

    nodes: list[dict[str, Any]] = [
        {
            "id": "n-loc",
            "dept": "locations",
            "title": "Location Lock & Permit Check",
            "time": "T-2h",
            "status": "ready",
            "notes": f"{day_label} · Verify NOC, base camp & unit parking",
            "x": 60,
            "y": 60,
        },
        {
            "id": "n-trn",
            "dept": "transport",
            "title": "Unit Move & Gear Trucks",
            "time": "T-1.5h",
            "status": "ready",
            "notes": "Convoy dispatch, generator & camera truck positioning",
            "x": 60,
            "y": 210,
        },
        {
            "id": "n-cat",
            "dept": "catering",
            "title": "Crew Breakfast & Craft",
            "time": "T-1h",
            "status": "ready",
            "notes": "Hot service at base camp; hydrate & night-meal prep" if is_night else "Hot breakfast at base camp",
            "x": 60,
            "y": 360,
        },
        {
            "id": "n-art",
            "dept": "art",
            "title": "Set Dressing & Props",
            "time": call_time,
            "status": "in_progress",
            "notes": "Hero props, practicals & set readiness check",
            "x": 340,
            "y": 60,
        },
        {
            "id": "n-lgt",
            "dept": "lighting",
            "title": "Pre-Light & Rigging",
            "time": call_time,
            "status": "in_progress",
            "notes": "Night exterior condors & wet-down power" if is_night else "Key/fill rig & grip safety check",
            "x": 340,
            "y": 210,
        },
        {
            "id": "n-cst",
            "dept": "costume",
            "title": "Wardrobe & Continuity",
            "time": call_time,
            "status": "pending",
            "notes": "Principal & stunt doubles wardrobe check",
            "x": 340,
            "y": 360,
        },
        {
            "id": "n-muh",
            "dept": "makeup",
            "title": "HMU & Prosthetics",
            "time": call_time,
            "status": "pending",
            "notes": "Cast call into trailer; continuity blood/rain touch-ups",
            "x": 340,
            "y": 510,
        },
        {
            "id": "n-stn",
            "dept": "stunts",
            "title": "Stunt Rehearsal & Safety Gate",
            "time": "+1h",
            "status": "pending" if is_stunt else "ready",
            "notes": "Coordinator sign-off, harness/rigging & medic on standby",
            "x": 620,
            "y": 60,
        },
        {
            "id": "n-cast",
            "dept": "cast",
            "title": "Cast Blocking & Rehearsal",
            "time": "+1.5h",
            "status": "pending",
            "notes": "On-set blocking with Director & 1st AD",
            "x": 620,
            "y": 210,
        },
        {
            "id": "n-cam",
            "dept": "camera",
            "title": "Camera Setup & Lens Test",
            "time": "+1.5h",
            "status": "pending",
            "notes": "A/B cam framing, Steadicam/gimbal balance",
            "x": 620,
            "y": 360,
        },
        {
            "id": "n-snd",
            "dept": "sound",
            "title": "Sound & Comms Check",
            "time": "+1.5h",
            "status": "pending",
            "notes": "Lavs, boom, IFB & walkie channels",
            "x": 620,
            "y": 510,
        },
        {
            "id": "n-dir",
            "dept": "direction",
            "title": "Principal Photography / Roll",
            "time": "+2h",
            "status": "pending",
            "notes": f"Execute scenes · target wrap {wrap_time}",
            "x": 900,
            "y": 210,
        },
        {
            "id": "n-vfx",
            "dept": "vfx",
            "title": "VFX Plates & Lidar / HDRI",
            "time": "+4h",
            "status": "pending" if is_vfx else "ready",
            "notes": "Clean plates, chrome ball & lens distortion grids",
            "x": 900,
            "y": 360,
        },
        {
            "id": "n-prod",
            "dept": "production",
            "title": "DPR & Wrap Sign-off",
            "time": wrap_time,
            "status": "pending",
            "notes": "Daily Progress Report, OT log & next-day call sheet",
            "x": 1180,
            "y": 140,
        },
        {
            "id": "n-post",
            "dept": "post",
            "title": "DIT Offload & Dailies",
            "time": wrap_time,
            "status": "pending",
            "notes": "Dual-checksum LTO/RAID backup & editorial sync",
            "x": 1180,
            "y": 320,
        },
    ]

    edges: list[dict[str, str]] = [
        {"id": "e1", "from": "n-loc", "to": "n-art"},
        {"id": "e2", "from": "n-loc", "to": "n-lgt"},
        {"id": "e3", "from": "n-trn", "to": "n-lgt"},
        {"id": "e4", "from": "n-trn", "to": "n-cam"},
        {"id": "e5", "from": "n-cat", "to": "n-cast"},
        {"id": "e6", "from": "n-art", "to": "n-stn"},
        {"id": "e7", "from": "n-lgt", "to": "n-cam"},
        {"id": "e8", "from": "n-cst", "to": "n-cast"},
        {"id": "e9", "from": "n-muh", "to": "n-cast"},
        {"id": "e10", "from": "n-stn", "to": "n-dir"},
        {"id": "e11", "from": "n-cast", "to": "n-dir"},
        {"id": "e12", "from": "n-cam", "to": "n-dir"},
        {"id": "e13", "from": "n-snd", "to": "n-dir"},
        {"id": "e14", "from": "n-dir", "to": "n-vfx"},
        {"id": "e15", "from": "n-dir", "to": "n-prod"},
        {"id": "e16", "from": "n-vfx", "to": "n-post"},
        {"id": "e17", "from": "n-cam", "to": "n-post"},
    ]

    return {
        "id": "default",
        "title": title,
        "prompt": clean_prompt,
        "nodes": nodes,
        "edges": edges,
    }
