# §12.6.2 Box Plots Summarize Data by Quartile — generates the chapter's boxplot
# figure (chapters/12-quality-metrics/cfd-boxplot.svg) from the running
# customer-found-defect dataset. Standard library only, deterministic output.
#
#   python3 cfd_boxplot_svg.py                 # print the SVG (used by run-all.sh)
#   python3 cfd_boxplot_svg.py path/to/out.svg # write the figure
#
# The chapter displays cfd-boxplot.png (the EPUB build rejects SVG); after
# regenerating the SVG, refresh it with
#   rsvg-convert -z 2 cfd-boxplot.svg -o cfd-boxplot.png
#
# Quartiles use the chapter's convention: Q1 and Q3 are the medians of the lower
# and upper halves, excluding the overall median when n is odd.
import statistics
import sys

cfds = [2, 4, 5, 5, 7, 8, 9, 10, 12, 14, 23]


def five_number_summary(data):
    xs = sorted(data)
    n = len(xs)
    half = n // 2
    lower, upper = xs[:half], xs[half + (n % 2):]
    q1, med, q3 = statistics.median(lower), statistics.median(xs), statistics.median(upper)
    iqr = q3 - q1
    lo_fence, hi_fence = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    inside = [x for x in xs if lo_fence <= x <= hi_fence]
    outliers = [x for x in xs if x < lo_fence or x > hi_fence]
    return dict(q1=q1, med=med, q3=q3, iqr=iqr, lo_fence=lo_fence, hi_fence=hi_fence,
                lo_whisker=min(inside), hi_whisker=max(inside), outliers=outliers)


def fmt(v):
    return f"{v:g}"


def boxplot_svg(data, axis_max=25):
    s = five_number_summary(data)
    width, height = 640, 190
    left, right = 30, 610                      # x pixels of axis 0 and axis_max
    def x(v):
        return left + (right - left) * v / axis_max
    box_top, box_bot = 62, 102
    mid = (box_top + box_bot) / 2
    axis_y = 150
    ink, light = "#222", "#888"
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" font-family="Helvetica, Arial, sans-serif" '
        f'font-size="13" fill="{ink}">',
        "<title>Boxplot of customer-found defects per release</title>",
        f"<desc>Box from Q1 = {fmt(s['q1'])} to Q3 = {fmt(s['q3'])} with the median at "
        f"{fmt(s['med'])}; whiskers reach {fmt(s['lo_whisker'])} and {fmt(s['hi_whisker'])}; "
        f"the value {', '.join(fmt(o) for o in s['outliers'])} lies beyond the upper fence "
        f"of {fmt(s['hi_fence'])} and is drawn as an outlier.</desc>",
        f'<rect width="{width}" height="{height}" fill="#fff"/>',
    ]
    # whiskers: line from each box edge to the whisker end, with an end cap
    for a, b in ((s["lo_whisker"], s["q1"]), (s["q3"], s["hi_whisker"])):
        out.append(f'<line x1="{x(a):.1f}" y1="{mid}" x2="{x(b):.1f}" y2="{mid}" '
                   f'stroke="{ink}" stroke-width="1.5"/>')
    for w in (s["lo_whisker"], s["hi_whisker"]):
        out.append(f'<line x1="{x(w):.1f}" y1="{mid - 12}" x2="{x(w):.1f}" y2="{mid + 12}" '
                   f'stroke="{ink}" stroke-width="1.5"/>')
    # box and median
    out.append(f'<rect x="{x(s["q1"]):.1f}" y="{box_top}" width="{x(s["q3"]) - x(s["q1"]):.1f}" '
               f'height="{box_bot - box_top}" fill="#ddd" stroke="{ink}" stroke-width="1.5"/>')
    out.append(f'<line x1="{x(s["med"]):.1f}" y1="{box_top}" x2="{x(s["med"]):.1f}" '
               f'y2="{box_bot}" stroke="{ink}" stroke-width="3"/>')
    # upper fence (dashed) and outliers
    hf = x(s["hi_fence"])
    out.append(f'<line x1="{hf:.1f}" y1="{box_top - 8}" x2="{hf:.1f}" y2="{axis_y}" '
               f'stroke="{light}" stroke-width="1" stroke-dasharray="4 3"/>')
    out.append(f'<text x="{hf - 5:.1f}" y="{box_bot + 22}" text-anchor="end" fill="#555">'
               f'upper fence {fmt(s["hi_fence"])}</text>')
    for o in s["outliers"]:
        out.append(f'<circle cx="{x(o):.1f}" cy="{mid}" r="5" fill="#fff" stroke="{ink}" '
                   f'stroke-width="1.5"/>')
    # labels: two rows above the box so neighbors (12 and 14) never collide
    def label(v, text, y):
        out.append(f'<text x="{x(v):.1f}" y="{y}" text-anchor="middle">{text}</text>')
    label(s["lo_whisker"], f"min {fmt(s['lo_whisker'])}", 24)
    label(s["hi_whisker"], f"whisker {fmt(s['hi_whisker'])}", 24)
    for o in s["outliers"]:
        label(o, f"outlier {fmt(o)}", 24)
    label(s["q1"], f"Q1 = {fmt(s['q1'])}", 48)
    label(s["med"], f"median {fmt(s['med'])}", 48)
    label(s["q3"], f"Q3 = {fmt(s['q3'])}", 48)
    # IQR bracket under the box
    yb = box_bot + 10
    out.append(f'<path d="M{x(s["q1"]):.1f},{yb - 4} V{yb} H{x(s["q3"]):.1f} V{yb - 4}" '
               f'fill="none" stroke="#555" stroke-width="1"/>')
    label((s["q1"] + s["q3"]) / 2, f"IQR = {fmt(s['iqr'])}", yb + 15)
    # axis with ticks every unit, numbered every 5
    out.append(f'<line x1="{left}" y1="{axis_y}" x2="{right}" y2="{axis_y}" stroke="{ink}"/>')
    for v in range(axis_max + 1):
        tall = 6 if v % 5 == 0 else 3
        out.append(f'<line x1="{x(v):.1f}" y1="{axis_y}" x2="{x(v):.1f}" '
                   f'y2="{axis_y + tall}" stroke="{ink}"/>')
        if v % 5 == 0:
            label(v, str(v), axis_y + 20)
    label(axis_max / 2, "customer-found defects per release", axis_y + 37)
    out.append("</svg>")
    return "\n".join(out) + "\n"


summary = five_number_summary(cfds)
assert (summary["q1"], summary["med"], summary["q3"], summary["iqr"]) == (5, 8, 12, 7)
assert (summary["lo_whisker"], summary["hi_whisker"], summary["outliers"]) == (2, 14, [23])
assert summary["hi_fence"] == 22.5

svg = boxplot_svg(cfds)
if len(sys.argv) > 1:
    with open(sys.argv[1], "w", encoding="utf-8") as f:
        f.write(svg)
else:
    sys.stdout.write(svg)
