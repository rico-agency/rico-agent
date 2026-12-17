"""The saved choices of a project (rico.json) and the model of each agent."""
import json

from . import core
from .core import DATA, MODELS


def cfg_path(project):
    return DATA / project / "rico.json"


def set_lang(cfg):
    core.LANG = (cfg or {}).get("lang", "en")
    return cfg


def load_cfg(project):
    p = cfg_path(project)
    return set_lang(json.loads(p.read_text())) if p.exists() else None


def save_cfg(cfg):
    p = cfg_path(cfg["project"])
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n")


def tiers_of(harness, cfg=None):
    """The model of each level for a tool: the ones the user chose at `rico install` when the tool has none of its own, else the catalog's."""
    return (cfg or {}).get("tiers", {}).get(harness) or MODELS[harness].get("tiers")


def default_model(harness, meta, cfg=None):
    tiers = tiers_of(harness, cfg)
    if not tiers:
        return None, None
    effort = meta.get("effort")
    if effort and effort not in MODELS[harness]["efforts"]:
        effort = "xhigh" if effort == "max" and "xhigh" in MODELS[harness]["efforts"] else None
    return tiers.get(meta.get("tier", "standard")) or None, effort  # no model: the agent uses the model of the session


def resolved(cfg, name, harness, meta):
    model, effort = default_model(harness, meta, cfg)
    chosen = cfg.get("agents", {}).get(name, {}).get(harness, {})
    return chosen.get("model", model), chosen.get("effort", effort)
