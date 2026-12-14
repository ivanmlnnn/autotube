"""Deterministic context-aware visual direction for IVTECH AutoTube.

The director selects a visual language from the story mode/category and supplies
scene-specific environment guidance. It never claims a reconstruction is factual
without source material.
"""
from __future__ import annotations

import re
from typing import Any

VISUAL_MODES = {"cinematic_3d", "stickman_3d", "documentary_motion_graphics", "hybrid"}

REGION_HINTS = {
    "bali": ("Bali, Indonesia", "tropical volcanic island, Balinese temple compounds, carved stone gates, rice terraces and coastal vegetation"),
    "java": ("Java, Indonesia", "volcanic Java landscape, rice fields, dense settlements and region-appropriate Javanese architecture"),
    "aceh": ("Aceh, Sumatra, Indonesia", "northern Sumatran coastal terrain, tropical vegetation and Acehnese vernacular architecture"),
    "sumatra": ("Sumatra, Indonesia", "humid Sumatran rainforest, volcanic terrain and river/coastal settlements"),
    "kalimantan": ("Kalimantan, Indonesia", "Borneo rainforest, wide rivers, peatland and stilt-house settlements"),
    "sulawesi": ("Sulawesi, Indonesia", "distinctive Sulawesi highlands, coastal bays and region-appropriate vernacular architecture"),
    "maluku": ("Maluku, Indonesia", "eastern Indonesian island chain, volcanic coastlines and maritime settlements"),
    "ntt": ("East Nusa Tenggara, Indonesia", "dry savanna islands, rugged hills and local stone/wood architecture"),
    "indonesia": ("Indonesia", "tropical volcanic islands, region-specific vernacular architecture, local vegetation"),
    "papua": ("Papua, Indonesia", "Papuan highlands or coastal rainforest according to the named location; do not substitute Javanese architecture"),
    "bekasi": ("Bekasi, West Java, Indonesia", "West Java lowland urban and riverine environment"),
    "mont saint-michel": ("Normandy, France", "tidal bay, rocky tidal island, medieval abbey silhouette, stone ramparts"),
    "norse": ("Scandinavia", "cold northern coastline, timber halls, fjords, period-appropriate Norse material culture"),
    "greek": ("Ancient Greece", "Mediterranean terrain, stone sanctuaries, period-appropriate classical architecture"),
}

def _has(text: str, terms: tuple[str, ...]) -> bool:
    return any(term in text for term in terms)

def direct_visuals(topic: str, category: str = "", mode: str = "", pillar: str = "",
                   region: str = "", era: str = "", requested_mode: str = "auto") -> dict[str, Any]:
    text = " ".join((topic, category, mode, pillar, region, era)).lower()
    resolved_region = region.strip()
    regional_detail = ""
    if "papua" in text:
        resolved_region = resolved_region or "Papua, Indonesia"
        regional_detail = "Papuan highlands or coastal rainforest according to the named location; do not substitute Javanese architecture"
    else:
        for key, (label, detail) in REGION_HINTS.items():
            if key in text:
                resolved_region = resolved_region or label
                regional_detail = detail
                break

    if requested_mode in VISUAL_MODES:
        visual_mode = requested_mode
        reason = "Explicit visual direction supplied by the creator."
    elif mode == "tragedy" or _has(text, ("disaster", "volcano", "earthquake", "flood", "war", "tragedy", "shipwreck", "survival", "legend", "myth", "monster", "creature")):
        visual_mode = "cinematic_3d"
        reason = "The story depends on physical environments, scale, characters, and visible cause-and-effect."
    elif mode in ("fact",) or _has(text, ("archaeology", "ancient", "history", "science", "documentary", "timeline")):
        visual_mode = "hybrid"
        reason = "Use cinematic context scenes only where useful, supported by clear maps, timelines, and evidence graphics."
    elif pillar == "social_experiment" or _has(text, ("social experiment", "comedy", "reaction test", "prank")):
        visual_mode = "stickman_3d"
        reason = "Simplified expressive characters make the human reactions easiest to read."
    else:
        visual_mode = "cinematic_3d"
        reason = "Default to story-specific 3D staging; do not force generic stickmen."

    environment = "story-specific environment derived from the supplied place and era"
    if regional_detail:
        environment = regional_detail
    elif _has(text, ("forest", "jungle", "hutan", "rainforest")):
        environment = "dense forest with layered canopy, undergrowth, uneven ground, and story-appropriate weather"
    elif _has(text, ("island", "coast", "ocean", "sea", "island", "pulau", "laut")):
        environment = "coastal or island environment with shoreline, water depth, waves, and atmospheric distance"
    elif _has(text, ("volcano", "gunung", "eruption", "eruption")):
        environment = "volcanic landscape with crater, ash plume, smoke, and terrain scale"
    elif _has(text, ("temple", "candi", "abbey", "castle", "fortress")):
        environment = "period-appropriate monumental architecture with recognizable silhouette and material detail"

    return {
        "visual_mode": visual_mode,
        "visual_reason": reason,
        "region": resolved_region,
        "era": era.strip() or "not specified; avoid inventing precise period details",
        "environment": environment,
        "character_policy": "Use consistent story-specific 3D characters; use stickman only when visual_mode is stickman_3d.",
        "reconstruction_label": "DRAMATISED RECONSTRUCTION" if mode == "tragedy" else "",
        "non_graphic": mode == "tragedy",
    }

def validate_scene_contract(scene: dict[str, Any]) -> list[str]:
    problems: list[str] = []
    action = str(scene.get("action") or "").strip().lower()
    if len(action) < 12:
        problems.append("missing_specific_action")
    if _has(action, ("stands", "looks", "points")) and len(action.split()) < 8:
        problems.append("idle_pose_only")
    if not (scene.get("visual_prompt") or scene.get("visualPrompt")):
        problems.append("missing_visual_prompt")
    return problems
