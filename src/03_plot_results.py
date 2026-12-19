import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.ticker import PercentFormatter
from common import CFG, FIGS, NOTE, REGIONS, TABLES, np, quantiles, read, sample
from model import simulate

FIGS.mkdir(exist_ok=True, parents=True)
ink, blue, amber = "#162E45", "#0069A0", "#BB4D00"
plt.rcParams.update({"font.size":11, "text.color":ink, "axes.labelcolor":ink,
                     "axes.spines.top":False, "axes.spines.right":False,
                     "axes.edgecolor":"#A9B5C2", "ytick.color":ink, "xtick.color":ink})
price = CFG["figure_price"]
regions = ["Metro", "Smaller cities", "Rural"]
directions = ["benefit_to_loss", "loss_to_benefit"]
labels = ["Benefit to loss", "Loss to benefit"]


def frame(number, title, subtitle, size=(12, 6)):
    fig = plt.figure(figsize=size)
    fig.text(.06, .9, f"{number:02}    {title}", weight="bold", fontsize=18)
    fig.text(.06, .83, subtitle, fontsize=11)
    fig.text(.06, .04, NOTE, fontsize=10, color="#42576A")
    return fig


def save(fig, name):
    fig.savefig(FIGS / name, dpi=240)
    plt.close(fig)


d = sample()
net = simulate(d, price)[2]
fig = frame(1, "Net burden by income quintile",
            f"EUR {price}/tCO₂   •   Negative values indicate a net benefit. Q1 is the lowest income group.")
axes = fig.subplots(1, 3, sharey=True)
fig.subplots_adjust(left=.09, right=.98, bottom=.2, top=.66, wspace=.09)
for ax, region, title in zip(axes, REGIONS, regions):
    ax.set_title(title, weight="bold")
    ax.axhline(0, color=ink, lw=1)
    ax.grid(axis="y", color="#DFE6EB")
    ax.set_axisbelow(True)
    for i, color in enumerate([blue, amber]):
        boxes = []
        for q in range(1, 6):
            mask = (d["region_type"] == region) & (d["income_quintile"] == q)
            values = quantiles(net[i, mask], d["weight"][mask], [.05,.25,.5,.75,.95])
            boxes.append(dict(zip(["whislo","q1","med","q3","whishi"], values)))
        ax.bxp(boxes, positions=np.arange(1,6)+(.19 if i else -.19), widths=.33,
               manage_ticks=False, showfliers=False, patch_artist=True,
               boxprops=dict(facecolor=color, edgecolor=color),
               medianprops=dict(color="white", linewidth=1.6),
               whiskerprops=dict(color=color), capprops=dict(color=color))
    ax.set_xticks(range(1,6), [f"Q{i}" for i in range(1,6)])
axes[0].set_ylabel("Net burden (% of annual income)")
fig.legend(handles=[Patch(color=blue,label="A   Equal dividend"), Patch(color=amber,label="B   Targeted rebate")],
           loc="center", bbox_to_anchor=(.5,.76), frameon=False, ncol=2)
fig.text(.06,.105,"Weighted percentiles    /    Box: 25–75    •    White line: median    •    Whiskers: 5–95")
save(fig,"fig1_burden.png")

rows = [r for r in read(TABLES/"cells.csv") if float(r["price"]) == price]
fig = frame(2, "Who changes status under the targeted rebate?",
            f"Equal dividend → targeted rebate   •   EUR {price}/tCO₂   •   Weighted share of each region and quintile")
axes = fig.subplots(1,2,sharey=True)
fig.subplots_adjust(left=.15, right=.97, bottom=.27, top=.69, wspace=.07)
arrays = [100*np.array([float(r[key]) for r in rows]).reshape(3,5) for key in directions]
top = max(10, np.ceil(np.max(arrays)/10)*10)
for ax, a, title in zip(axes, arrays, labels):
    im = ax.imshow(a, cmap="Blues", vmin=0, vmax=top, aspect="auto")
    ax.set_title(title, weight="bold", pad=12)
    ax.set_xticks(range(5), [f"Q{i}" for i in range(1,6)])
    ax.set_yticks(range(3), regions)
    ax.tick_params(length=0, pad=7)
    ax.spines[:].set_visible(False)
    for (i,j), v in np.ndenumerate(a):
        ax.text(j,i,f"{v:.1f}%",ha="center",va="center",weight="bold",
                color="white" if v/top>.58 else ink)
fig.colorbar(im, cax=fig.add_axes([.32,.145,.44,.025]), orientation="horizontal",
             format=PercentFormatter(100, decimals=0))
save(fig,"fig2_reversals.png")

rows = read(TABLES/"sensitivity.csv")
fig = frame(3, "Reversal rates across carbon prices",
            f"{CFG['draws']} paired draws   •   Points show medians and bars span the 5th to 95th percentiles.")
ax = fig.subplots()
fig.subplots_adjust(left=.12,right=.96,top=.68,bottom=.25)
for i, (metric, color) in enumerate(zip(directions, [amber,blue])):
    lo, med, hi = 100*np.array([[float(r[k]) for k in ("p05","median","p95")]
                              for r in rows if r["metric"]==metric]).T
    x = np.arange(len(med)) + (.11 if i else -.11)
    ax.errorbar(x,med,yerr=[med-lo,hi-med],color=color,fmt=["o","s"][i],ms=9,
                capsize=7,lw=2,label=labels[i])
    for xi, yi in zip(x,med):
        ax.text(xi+.037,yi,f"{yi:.1f}%",va="center",color=color,weight="bold")
ax.set_xticks(range(len(CFG["prices"])), CFG["prices"])
ax.set_xlim(-.45,len(CFG["prices"])-.55)
ax.set_ylim(bottom=0)
ax.yaxis.set_major_formatter(PercentFormatter(100, decimals=0))
ax.set_ylabel("Weighted share of households")
ax.set_xlabel("Carbon price (EUR/tCO₂)")
ax.grid(axis="y",color="#DFE6EB")
ax.legend(loc="lower center",bbox_to_anchor=(.5,1),ncol=2,frameon=False)
fig.text(.06,.108,"Rates coincide because costs and rebates scale proportionally with price in each draw.")
save(fig,"fig3_intervals.png")
