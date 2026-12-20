from geometry import OUT
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

INK = "#182e47"
COLORS = {"continue": "#435575", "pause": "#9554a3", "retreat": "#007968", "replay": "#c56321"}


def report():
    sv = pd.read_csv(OUT / "survivors.csv.gz")
    rows = []
    for (design, region), v in sv.groupby(["design", "region"]):
        intact = v[~v.broken_by_compare]
        taut = intact[intact.pre > 0]
        rows.append(
            dict(
                design=design,
                region=region,
                survivors=len(v),
                eligible_taut=len(taut),
                broken_by_compare=v.broken_by_compare.sum(),
                later_loss=v.lost_later.sum(),
                taut_lower_pre=(taut.retreat < taut.pre).sum(),
                taut_lower_post=(taut.retreat < taut.post).sum(),
                taut_lower_command=(taut.retreat < taut.before_motion).sum(),
                taut_lower_continue=(taut.retreat < taut.continued).sum(),
                taut_to_slack=(taut.retreat <= 0).sum(),
                slack_to_taut=((intact.pre <= 0) & (intact.retreat > 0)).sum(),
                signed_increase=(intact.retreat > intact.pre).sum(),
                mean_pre=taut.pre.mean(),
                mean_post=taut.post.mean(),
                mean_retreat=taut.retreat.mean(),
                mean_continued=taut.continued.mean(),
            )
        )
    pd.DataFrame(rows).to_csv(OUT / "unloading.csv", index=False)
    stats = pd.read_csv(OUT / "analysis.csv")
    stats[stats.metric == "final_peak_N"].to_csv(OUT / "peaks.csv", index=False)
    primary = stats.query("design=='protect' and comparator=='continue' and subset=='confirmed'")
    primary.to_csv(OUT / "primary.csv", index=False)
    a = pd.read_csv(OUT / "aligned.csv.gz")
    a = a.query("seed==31000 and region=='apical'").copy()
    a.to_csv(OUT / "example.csv", index=False)
    plt.rcParams.update(
        {
            "font.size": 10,
            "text.color": INK,
            "axes.labelcolor": INK,
            "xtick.color": INK,
            "ytick.color": INK,
        }
    )
    fig, axes = plt.subplots(2, 2, figsize=(12, 7.6))
    fig.subplots_adjust(top=0.775, bottom=0.145, hspace=0.46, wspace=0.22, left=0.085, right=0.965)
    fig.text(
        0.06, 0.93, "A short retreat unloaded fibers near the root tip", fontsize=20, weight="bold"
    )
    fig.text(
        0.06,
        0.88,
        "Guided FDI 31 simulation   /   Protective assumption   /   Example 31000   /   Loss at 6.8 s, retreat begins 0.2 s later",
        fontsize=11,
    )
    for ax, (title, key, scale, unit) in zip(
        axes.flat,
        [
            ("Motor command", "motor_mm", 1000, "Position (µm)"),
            ("Actuator reaction", "force_N", 1, "Force (N)"),
            ("Surviving apical attachments", "survivor_strain", 100, "Mean strain (%)"),
            ("First cuts in the same apical group", "cleaved", 100, "Cleaved (%)"),
        ],
    ):
        for arm, style in [("replay", ":"), ("continue", "-"), ("pause", "--"), ("retreat", "-")]:
            p = a[a.arm == arm]
            ax.plot(
                p.since_loss_s, p[key] * scale, style, label=arm.title(), color=COLORS[arm], lw=2.3
            )
        ax.axvline(0, ls=":", color=INK)
        ax.axvspan(0.2, 2.2, color="#008571", alpha=0.075)
        ax.set(xlim=(-1.1, 3.2), ylabel=unit, xlabel="Seconds from partial loss")
        ax.set_title(title, weight="bold", loc="left")
        ax.grid(axis="y", alpha=0.24)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0, 0].set_ylim(10, 31)
    axes[0, 1].set_ylim(0.35, 1.55)
    axes[1, 0].set_ylim(0.5, 2.9)
    axes[1, 1].set_ylim(0.42, 0.89)
    fig.legend(
        *axes[0, 0].get_legend_handles_labels(),
        loc="upper left",
        bbox_to_anchor=(0.05, 0.863),
        ncol=4,
        frameon=False
    )
    fig.text(
        0.065,
        0.035,
        "Dotted vertical line marks the break. Shading spans retreat, dwell and return. Overlapping curves share the same values.",
        size=10,
    )
    fig.savefig(OUT / "event.png", dpi=155)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(11, 5.8))
    fig.subplots_adjust(left=0.22, right=0.96, top=0.77, bottom=0.22)
    fig.text(0.045, 0.9, "Did the retreat lower the later peak?", size=20, weight="bold")
    fig.text(
        0.046,
        0.832,
        "Mean paired differences across all 40 virtual cases per design. Bars show 95% simulation intervals.",
        size=11,
    )
    designs = ["protect", "flat", "vehicle", "accelerate", "strength", "long_recovery"]
    labels = [
        "Protection",
        "No strain effect",
        "No enzyme",
        "Acceleration",
        "Weaker attachments",
        "100 s recovery",
    ]
    for j, comp in enumerate(["continue", "replay"]):
        q = (
            stats.query("metric=='final_peak_N' and comparator==@comp and subset=='policy'")
            .set_index("design")
            .loc[designs]
        )
        ax.errorbar(
            q["mean"] * 1000,
            np.arange(len(designs)) + 0.22 * j - 0.11,
            xerr=np.stack([q["mean"] - q["p2.5"], q["p97.5"] - q["mean"]]) * 1000,
            fmt="o",
            capsize=3,
            color=COLORS[comp],
            label="Retreat minus " + comp,
        )
    ax.axvline(0, color=INK, lw=1)
    ax.set_yticks(np.arange(len(labels)), labels)
    ax.invert_yaxis()
    ax.set_xlabel("Change in final peak (mN)      •      Negative favors retreat")
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.grid(axis="x", alpha=0.22)
    fig.legend(loc="lower center", bbox_to_anchor=(0.5, 0.005), ncol=2, frameon=False)
    fig.savefig(OUT / "contrast.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    report()
