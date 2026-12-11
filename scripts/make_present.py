"""Sinh ket-qua/present.pdf (5 slide) tu so lieu do duoc trong repo.

    python scripts/make_present.py

Chi dung bang, bieu do, so do; khong chen anh camera, anh CVAT hay BEV (SUBMISSION.md).
Nguon so: ket-qua/do_nghiem_r0.csv, SO-LIEU-R0.md, qc5.csv, schedule*.csv.
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

ROOT = Path(__file__).resolve().parents[1]
W, H = 11.69, 8.27
CODES = ("E1", "E2", "E3", "E4", "E6", "E7", "E8", "E9")
RULE = {"E1": "R-TTV-04", "E2": "R-TTV-01", "E3": "R-TTV-02", "E4": "R-TTV-07",
        "E6": "R-TTV-03/06", "E7": "R-TTV-05", "E8": "R-TTV-08", "E9": "R-TTV-09"}
TARGET = {"L1": 3.9, "L2": 3.2, "L3": 3.2, "L4": 4.7, "L5": 4.8}
NAME = {"L1": "Vu", "L2": "Hien", "L3": "Tung", "L4": "Phat", "L5": "Huy"}


def audit_rows():
    """Tong hop so dong nhat ky may do: vong 1 (nen r0) va vong 2 (con lai sau cong QC)."""
    out = []
    for name, label in (("ket-qua/audit_log_r1.csv", "Vong 1 nen r0"),
                        ("ket-qua/audit_log_r2.csv", "Vong 2 sau cong QC")):
        table = rows(name)
        top = Counter(r["ma_loi"] for r in table).most_common(3)
        fixed = sum(1 for r in table if r["da_sua"] == "co")
        out.append([label, len(table), ", ".join(f"{c} {n}" for c, n in top),
                    f"{fixed} / {len(table) - fixed}"])
    return out


def json_rows(path):
    import json
    return json.loads((ROOT / path).read_text(encoding="utf-8-sig"))


def gate_counts(path="ket-qua/do_nghiem_gate1.csv"):
    """Dem co va so hop xac minh 2 phuong phap tren ban sau cong QC vong 1."""
    flags, confirm = Counter(), Counter()
    table = rows(path)
    for r in table:
        flags[r["lat"]] += len(codes_of(r["ma_loi"]))
        if codes_of(r["xac_minh"]):
            confirm[r["lat"]] += 1
    return flags, confirm


def codes_of(cell):
    return [c for c in (cell or "").split("|") if c]


def rows(path):
    with (ROOT / path).open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def new_slide(title, subtitle=""):
    fig = plt.figure(figsize=(W, H))
    fig.patch.set_facecolor("white")
    fig.text(0.045, 0.945, title, fontsize=19, weight="bold", va="top")
    if subtitle:
        fig.text(0.045, 0.903, subtitle, fontsize=10.5, va="top", color="#333333")
    fig.add_artist(plt.Line2D([0.04, 0.96], [0.882, 0.882], transform=fig.transFigure,
                              color="#2e548a", lw=1.6))
    fig.text(0.045, 0.028, "Nhom 2A202603078-TruongTuanVu | Day 24 Day chuyen cuboid | so lieu do bang scripts/do_nghiem.py",
             fontsize=8, color="#666666")
    return fig


def table(fig, x, y, w, headers, data, widths=None, title="", fontsize=8.5, align=None, rowh=0.045):
    ax = fig.add_axes([x, y, w, rowh * (len(data) + 1) + 0.02])
    ax.axis("off")
    if title:
        fig.text(x, y + ax.get_position().height + 0.014, title, fontsize=10.5, weight="bold")
    t = ax.table(cellText=[list(headers)] + [[str(c) for c in row] for row in data],
                 colWidths=widths, cellLoc=align or "center", loc="upper center")
    t.auto_set_font_size(False)
    t.set_fontsize(fontsize)
    t.scale(1, 1.45)
    for (r, _c), cell in t.get_celld().items():
        if r == 0:
            cell.set_facecolor("#2e548a")
            cell.set_text_props(color="white", weight="bold")
        elif r % 2 == 0:
            cell.set_facecolor("#eef2f7")
        cell.set_edgecolor("#b9c4d1")
    return t


def bars(fig, x, y, w, h, labels, before, after, title, ylab, legend):
    ax = fig.add_axes([x, y, w, h])
    idx = list(range(len(labels)))
    ax.bar([i - 0.19 for i in idx], before, width=0.36, label=legend[0], color="#c83538")
    ax.bar([i + 0.19 for i in idx], after, width=0.36, label=legend[1], color="#2f8f5b")
    ax.set_xticks(idx, labels)
    ax.set_ylabel(ylab)
    ax.set_title(title, fontsize=10.8, weight="bold", loc="left")
    ax.legend(fontsize=8.3, frameon=False, loc="upper left")
    ax.grid(axis="y", color="#e3e8ef")
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    return ax


def slide1(pdf, meas, per_part):
    fig = new_slide("1 | Goi frame va pre-label", "30 frame / 5 phan viec - 354 hop PointPillars - seed 20261210 - SHA256 863653943fff...")
    table(fig, 0.045, 0.575, 0.52,
          ["Phan", "Tac gia", "Hop r0", "Co", "Xac minh 2 PP", "Nghi co nham", "Co/10 hop"],
          [[p, n, per_part[p]["boxes"], per_part[p]["flag"], per_part[p]["confirm"], per_part[p]["doubt"],
            f"{10 * per_part[p]['flags'] / per_part[p]['boxes']:.1f}"]
           for p, n in (("L1", "Vu"), ("L2", "Hien"), ("L3", "Tung"), ("L4", "Phat"), ("L5", "Huy"))],
          title="Phan bo theo phan viec")
    comp = Counter(m["class"] for m in meas)
    dist = Counter("<=30 m" if float(m["dist_m"]) <= 30 else "30-50 m" for m in meas)
    table(fig, 0.615, 0.575, 0.34, ["Thanh phan", "So"],
          [[c, n] for c, n in comp.most_common()]
          + [[k, dist[k]] for k in ("<=30 m", "30-50 m")]
          + [["occluded=1", 0], ["Tong", len(meas)]],
          title="Thanh phan lo (khong co Truck/Bus)", widths=[0.6, 0.4], align="left")
    table(fig, 0.045, 0.185, 0.91, ["Chi so", "Gia tri", "Y nghia voi tac gia"],
          [["Hop can soi lai (>= 1 co)", "255 / 354 (72%)", "diem bat dau cua luot T"],
           ["Loi xac minh 2 phuong phap", "215 / 354 (61%)", "E7 171 va E2 127 chiem 86%"],
           ["Sau cong QC tu dong", "136 / 354 (38%)", "trần ky thuat cho muc tiêu vong 2"],
           ["Cum diem <= 30 m chua co hop", "370 / 30 frame", "danh sach E5 trong qc5-frames.csv"],
           ["Khong có Truck/Bus va occluded", "0 / 354", "QC5 mien han ngach Truck/Bus"]],
          widths=[0.3, 0.22, 0.48], align="left",
          title="Ket luan: pre-label chua dat chuan nghiem thu, can day chuyen kiem")
    pdf.savefig(fig)
    plt.close(fig)


def slide2(pdf):
    fig = new_slide("2 | Day chuyen va phan vai", "Moi phan viec di qua 3 nguoi; vong 2 giu tac gia/frame, doi cho K1/K2")
    steps = [("pre-label\nPointPillars", "#5b7fae"), ("Tac gia (T)\nsua + snapshot", "#2e548a"),
             ("K1 vong 1\nkiem cheo", "#d98a1c"), ("K2 vong 1\nnhan hang", "#c83538"),
             ("Cong QC\nchecks.py", "#66708a"), ("Vong 2\nK1/K2 doi cho", "#2f8f5b"),
             ("QC5 + quyet\ndinh", "#1a3355")]
    x = 0.05
    for i, (label, color) in enumerate(steps):
        ax = fig.add_axes([x, 0.60, 0.115, 0.115])
        ax.axis("off")
        ax.add_patch(plt.Rectangle((0.02, 0.08), 0.96, 0.84, color=color))
        ax.text(0.5, 0.5, label, color="white", ha="center", va="center", fontsize=8.3, weight="bold")
        if i < len(steps) - 1:
            fig.text(x + 0.116, 0.645, "->", fontsize=12, color="#333333")
        x += 0.132
    sched, sched2 = rows("ket-qua/schedule.csv"), rows("ket-qua/schedule_r2.csv")
    s2 = {r["lat"]: r for r in sched2}
    table(fig, 0.045, 0.315, 0.615,
          ["Phan", "Frame (6 ma)", "T", "K1 v1", "K2 v1", "K1 v2", "K2 v2"],
          [[r["lat"], r["frames"], r["T"], r["K1"], r["K2"], s2[r["lat"]]["K1"], s2[r["lat"]]["K2"]]
           for r in sched], fontsize=8.1, widths=[0.09, 0.4, 0.103, 0.103, 0.103, 0.103, 0.095],
          title="Lich chuyen (schedule.csv / schedule_r2.csv)")
    table(fig, 0.70, 0.315, 0.255, ["Vai co dinh", "Nguoi"],
          [["Guideline + ma loi", "Vu"], ["Audit + snapshot", "Hien"], ["Script cong QC", "Tung"],
           ["Nghiem thu QC5", "Phat"], ["Dieu phoi + nop", "Huy"]],
          title="Vai phu trach", widths=[0.62, 0.38], align="left")
    fig.text(0.045, 0.115, "Task CVAT: DAY24-TTV-L1..L5 (#20-#24) mang frame sequence_05, lech lich tren; Huy tao lai bang\n"
                           "scripts/day24_setup.py --frames-file local/Ketqua/frames.txt roi doi chieu bang scripts/snapshot_all.py --find-tasks.",
             fontsize=9, color="#333333")
    pdf.savefig(fig)
    plt.close(fig)


def slide3(pdf, per_part, after_flags, after_confirm, final_flags, final_confirm):
    fig = new_slide("3 | Diem yeu -> hanh dong -> ket qua", "Don vi do: co cua 10 luat tren 10 hop; cung Data-VF, cung checks.py (hash 80ab95a9...)")
    parts = ["L1", "L2", "L3", "L4", "L5"]
    before = [round(10 * per_part[p]["flags"] / per_part[p]["boxes"], 1) for p in parts]
    after = [round(10 * after_flags[p] / per_part[p]["boxes"], 1) for p in parts]
    final = [round(10 * final_flags[p] / per_part[p]["boxes"], 1) for p in parts]
    idx = range(len(parts))
    ax = fig.add_axes([0.055, 0.415, 0.44, 0.40])
    for off, values, color, label in ((-0.26, before, "#c83538", "Nen r0"),
                                      (0.0, after, "#d98a1c", "Sau cong QC 1"),
                                      (0.26, final, "#2f8f5b", "Sau cong QC 2")):
        ax.bar([i + off for i in idx], values, width=0.24, label=label, color=color)
    ax.set_xticks(list(idx), parts)
    ax.set_ylabel("co / 10 hop")
    ax.set_title("Co/10 hop qua ba luong do", fontsize=10.8, weight="bold", loc="left")
    ax.legend(fontsize=8.3, frameon=False, loc="upper left")
    ax.grid(axis="y", color="#e3e8ef")
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    table(fig, 0.545, 0.40, 0.41, ["Nguoi", "Diem yeu do duoc", "Sau cong QC", "Muc tieu"],
          [[NAME[p], f'{per_part[p]["flags"]} co tren {per_part[p]["boxes"]} hop; '
                     f'{per_part[p]["doubt"]} hop mot phuong phap',
            f'{after_flags[p]}\u2192{final_flags[p]} co; xac minh {after_confirm[p]}\u2192{final_confirm[p]}',
            f'<= {TARGET[p]}']
           for p in parts],
          fontsize=7.9, widths=[0.13, 0.47, 0.27, 0.13], align="left",
          title="Bang theo doi cai thien (rubric: 7 x trung binh ty le dat)")
    fig.text(0.055, 0.125, "Ca nhom: 347 -> 175 -> 139 co (9,8 -> 4,9 -> 3,9 co/10 hop); hop loi xac minh 2 phuong phap\n"
                           "215 -> 65 -> 37 (-82,8%). Ty le dat = ( vong 2 - vong 1 ) / ( muc tieu - vong 1 ), chan [0, 1].",
             fontsize=9.3)
    pdf.savefig(fig)
    plt.close(fig)


def slide4(pdf, meas, tot, totx):
    fig = new_slide("4 | Script cong QC", "ket-qua/checks.py - 10 luat - moi ca gan co co so do A/B trong do_nghiem_r0.csv")
    data = [[c, tot[c], totx[c], "-" if not tot[c] else f"{totx[c] / tot[c]:.3f}", RULE[c]] for c in CODES]
    table(fig, 0.045, 0.40, 0.47, ["Ma", "Co", "2 PP xac minh", "Precision", "Rule ID"], data,
          widths=[0.14, 0.14, 0.26, 0.19, 0.27], title="Do chinh xac cua luat tren 354 hop")
    bars(fig, 0.575, 0.415, 0.375, 0.40, list(CODES), [tot[c] for c in CODES], [totx[c] for c in CODES],
         "So co va so ca xac minh theo luat", "so ca", ["Co A", "Xac minh 2 phuong"])
    table(fig, 0.045, 0.145, 0.91, ["Tinh huong", "Ca chung minh", "Xu ly vong 2"],
          [["Co dung ro nhat", "E7 s01f35 p5: A 1,092 m / B 1,111 m", "Phep do tam giu nguyen"],
           ["Co nham he thong", "E2 64/127 ca (s01f56 p13 A +0,527 / B -0,260)", "PX-01: can 2 phuong phap + view Side"],
           ["Thieu du kien dinh huong", "E1 9/26 ca (s05f32 p16 A 77,1 do, B trong)", "PX-03: ghi ro ly do, khong mien loi"],
           [" luat im lang", "E3 = 0, E9 = 0 tren r0", "Chi co y nghia khi so snapshot luot nguoi"]],
          fontsize=8.3, widths=[0.22, 0.42, 0.36], align="left", title="Vi du va de xuat doi quy tac")
    pdf.savefig(fig)
    plt.close(fig)


def slide5(pdf, audit=None, ev=None):
    fig = new_slide("5 | Quyet dinh lo va bai hoc", "Phieu QC 5 ap tren bo so hien co: 60 hop mau (12/phan), 30 frame quet, seed 20261210")
    table(fig, 0.045, 0.42, 0.53, ["Buoc khuon 8.5", "So do", "Ket qua"],
          [["1 Loi nang trong mau", "4 ca E1/E4 xac minh 2 PP", "Rework"],
           ["4 Loi chinh > 5%", "31/60 = 51,7% (Wilson 39,3-63,8%)", "Rework"],
           ["5 Con ca cho phan xu", "11/60 ambiguous_pending=yes", "Hold"],
           ["3 Han ngach mau", "60/60 hop, 12 moi phan viec", "dat"],
           ["Quet frame E5", "30/30 frame, 370 cum <= 30 m", "dat, cho camera"]],
          widths=[0.36, 0.4, 0.24], align="left", title="Quyét dinh hiên tai: REWORK")
    lessons = [["R_CENTER: recall\n(phep do 2 PP)", "0,994 (170/171)"],
               ["R_DAY bao nham", "64/127 ca mot phuong"],
               ["R_REVERSE, R_GHOST", "0/9 va 0/7 khop audit"],
               ["occluded trong r0", "0/354 hop"]]
    if ev:
        lessons += [["script_eval recall", f'{ev["recall"]} ({ev["khop"]}/{ev["audit_so_duoc"]})'],
                    ["script_eval precision", f'{ev["precision_toi_thieu"]} ({ev["khop"]}/{ev["co"]})']]
    table(fig, 0.615, 0.42, 0.34, ["Bai hoc co so", "Gia tri"], lessons,
          widths=[0.58, 0.42], title="Bai hoc", align="left")
    if audit:
        table(fig, 0.045, 0.30, 0.91, ["Nhat ky may do (dien_nhat_ky.py)", "Dong", "Ma loi nhieu nhat",
                                       "Da sua / con lai"], audit,
              widths=[0.34, 0.1, 0.3, 0.26], align="left", rowh=0.038,
              title="Bang chung dang co trong ho so (dot do may 11/12)")
    fig.text(0.045, 0.155,
             "Ke hoach tiep theo: vong 1 chay theo lich va xuat r1_L*_T/K1/K2; vong 2 chi ap dung de xuat da_duyet,\n"
             "mo lai mau tren r2_L*_K2 va ky quyet dinh (Release chi khi khong con loi nang va loi chinh <= 5%).\n"
             "Gold do coach cong bo phut 200: mo rong so lieu trong gold_report.md, khong dung nguon gold ngoai buoi.",
             fontsize=9.3)
    pdf.savefig(fig)
    plt.close(fig)


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=Path("ket-qua/present.pdf"))
    args = parser.parse_args(argv)
    meas = rows("ket-qua/do_nghiem_r0.csv")
    per_part = defaultdict(Counter)
    for m in meas:
        p = per_part[m["lat"]]
        p["boxes"] += 1
        p["flag"] += bool(m["ma_loi"])
        p["confirm"] += bool(m["xac_minh"])
        p["doubt"] += m["ket_luan"] == "nghi_co_nham"
        p["flags"] += len([c for c in m["ma_loi"].split("|") if c])
        for c in m["xac_minh"].split("|"):
            if c:
                p[c + "_x"] += 1
    tot = Counter()
    totx = Counter()
    for m in meas:
        for c in m["ma_loi"].split("|"):
            if c:
                tot[c] += 1
        for c in m["xac_minh"].split("|"):
            if c:
                totx[c] += 1
    out = (ROOT / args.out) if not args.out.is_absolute() else args.out
    out.parent.mkdir(parents=True, exist_ok=True)
    with PdfPages(str(out)) as pdf:
        slide1(pdf, meas, per_part)
        slide2(pdf)
        after_flags, after_confirm = gate_counts()
        final_flags, final_confirm = gate_counts("ket-qua/do_nghiem_gate2.csv")
        slide3(pdf, per_part, after_flags, after_confirm, final_flags, final_confirm)
        slide4(pdf, meas, tot, totx)
        slide5(pdf, audit_rows(), json_rows("ket-qua/script_eval_r1.json"))
    print(f"Da ghi {args.out} ({out.stat().st_size:,} byte, 5 slide)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())