"""The saved choices of a project (rico.json) and the model of each agent."""
import json

from . import core
from .core import DATA, LABELS, MODELS, TOOLS
from .ui import say


def cfg_path(project):
    return DATA / project / "rico.json"


def set_lang(cfg):
    core.LANG = (cfg or {}).get("lang", "en")
    return cfg


def load_cfg(project):
    p = cfg_path(project)
    if not p.exists():
        return None
    cfg = set_lang(json.loads(p.read_text()))
    gone = [h for h in cfg.get("harnesses", []) if h not in TOOLS]
    if gone:  # an AI tool an earlier version supported: nothing is built for it anymore, and `rico update` takes back what was installed
        cfg["harnesses"] = [h for h in cfg["harnesses"] if h in TOOLS]
        cfg["retired"] = sorted({*cfg.get("retired", []), *gone})
        say(f"  ⚠ {', '.join(gone)}: no longer supported. Rico now keeps {', '.join(LABELS.values())}. "
            "`rico update` removes what Rico installed for it; `rico tool <tool>` moves the project to another one. "
            "To stay on it: `npm install -g rico-agent@0.1.4`.")
    return cfg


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
