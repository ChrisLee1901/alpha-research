"""SHAP summary of the LightGBM model."""

import json
from pathlib import Path

import numpy as np


def shap_summary(
    model,
    X_sample,
    out=Path("reports/figures/shap_summary.png"),
    imp_out=Path("results/shap_importance.json"),
) -> dict:
    """Beeswarm plot + mean |SHAP| per feature (sorted, largest first)."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import shap

    sv = shap.TreeExplainer(model).shap_values(X_sample)
    imp = dict(zip(X_sample.columns, np.abs(sv).mean(axis=0).astype(float), strict=True))
    imp = dict(sorted(imp.items(), key=lambda kv: -kv[1]))
    out, imp_out = Path(out), Path(imp_out)
    out.parent.mkdir(parents=True, exist_ok=True)
    imp_out.parent.mkdir(parents=True, exist_ok=True)
    shap.summary_plot(sv, X_sample, show=False)
    plt.title("LightGBM SHAP (dev samples, features = factor ranks)")
    plt.tight_layout()
    plt.savefig(out, dpi=110)
    plt.close("all")
    imp_out.write_text(json.dumps(imp, indent=1), encoding="utf-8")
    return imp
