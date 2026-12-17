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


def default_model(harness, meta):
    tiers = MODELS[harness].get("tiers")
    if not tiers:
        return None, None
    effort = meta.get("effort")
    if effort and effort not in MODELS[harness]["efforts"]:
        effort = "xhigh" if effort == "max" and "xhigh" in MODELS[harness]["efforts"] else None
    return tiers[meta.get("tier", "standard")], effort


def resolved(cfg, name, harness, meta):
    model, effort = default_model(harness, meta)
    chosen = cfg.get("agents", {}).get(name, {}).get(harness, {})
    return chosen.get("model", model), chosen.get("effort", effort)
