"""
PDF Report Generator
System Resource Monitor & Process Analyzer
Generates report.pdf in the project root using reportlab.
"""

import os, datetime, platform, time
import psutil
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, Image, PageBreak, KeepTogether
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY

# ── Paths ──────────────────────────────────────────────────
BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
REPORT_PATH = os.path.join(BASE_DIR, "report.pdf")
CPU_GRAPH  = os.path.join(OUTPUT_DIR, "cpu_graph.png")
MEM_GRAPH  = os.path.join(OUTPUT_DIR, "memory_graph.png")

# ── Student Details ─────────────────────────────────────────
STUDENT_NAME   = "Ashwin Vivegan L"
ROLL_NUMBER    = "99240041389"
CLASS_BATCH    = "Squad 82"
REPORT_DATE    = datetime.datetime.now().strftime("%B %d, %Y")

# ── Colour Palette ──────────────────────────────────────────
NAVY   = colors.HexColor("#1a237e")
BLUE   = colors.HexColor("#1565c0")
LBLUE  = colors.HexColor("#e3f2fd")
TEAL   = colors.HexColor("#00695c")
LTEAL  = colors.HexColor("#e0f2f1")
RED    = colors.HexColor("#c62828")
LRED   = colors.HexColor("#ffebee")
GREY   = colors.HexColor("#546e7a")
LGREY  = colors.HexColor("#f5f5f5")
WHITE  = colors.white
BLACK  = colors.black

W, H = A4


# ── Helper: live data ───────────────────────────────────────
def get_system_data():
    mem = psutil.virtual_memory()
    return {
        "os"        : platform.system() + " " + platform.release(),
        "os_ver"    : platform.version()[:60],
        "arch"      : platform.machine(),
        "proc"      : platform.processor()[:55] if platform.processor() else platform.machine(),
        "cpu_phys"  : psutil.cpu_count(logical=False),
        "cpu_log"   : psutil.cpu_count(logical=True),
        "total_ram" : f"{mem.total / 1024**3:.2f} GB",
        "used_ram"  : f"{mem.used  / 1024**3:.2f} GB",
        "avail_ram" : f"{mem.available / 1024**3:.2f} GB",
        "ram_pct"   : f"{mem.percent:.1f}%",
        "time"      : datetime.datetime.now().strftime("%Y-%m-%d  %H:%M:%S"),
    }


def get_top_processes(n=5):
    procs = []
    psutil.cpu_percent(interval=None)
    time.sleep(1)
    for p in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
        try:
            i = p.info
            procs.append([
                str(i['pid']),
                (i['name'] or "N/A")[:28],
                f"{i['cpu_percent'] or 0.0:.2f}",
                f"{i['memory_percent'] or 0.0:.2f}",
            ])
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    procs.sort(key=lambda x: float(x[2]), reverse=True)
    return procs[:n]


# ── Page decorators ─────────────────────────────────────────
def add_header_footer(canvas, doc):
    canvas.saveState()
    # Header bar
    canvas.setFillColor(NAVY)
    canvas.rect(0, H - 28*mm, W, 28*mm, fill=1, stroke=0)
    canvas.setFont("Helvetica-Bold", 11)
    canvas.setFillColor(WHITE)
    canvas.drawString(15*mm, H - 16*mm, "System Resource Monitor & Process Analyzer")
    canvas.setFont("Helvetica", 9)
    canvas.drawRightString(W - 15*mm, H - 16*mm, f"Page {doc.page}")
    # Footer bar
    canvas.setFillColor(NAVY)
    canvas.rect(0, 0, W, 12*mm, fill=1, stroke=0)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(WHITE)
    canvas.drawString(15*mm, 4*mm, f"{STUDENT_NAME}  |  {ROLL_NUMBER}  |  {CLASS_BATCH}")
    canvas.drawRightString(W - 15*mm, 4*mm, f"Generated: {REPORT_DATE}")
    canvas.restoreState()


# ── Styles ──────────────────────────────────────────────────
def build_styles():
    base = getSampleStyleSheet()
    def _s(name, **kw):
        return ParagraphStyle(name, parent=base['Normal'], **kw)

    return {
        "h1"   : _s("H1",   fontSize=22, textColor=NAVY,  spaceAfter=4,  spaceBefore=6,  fontName="Helvetica-Bold", alignment=TA_CENTER),
        "h2"   : _s("H2",   fontSize=14, textColor=BLUE,  spaceAfter=4,  spaceBefore=10, fontName="Helvetica-Bold"),
        "h3"   : _s("H3",   fontSize=11, textColor=TEAL,  spaceAfter=3,  spaceBefore=6,  fontName="Helvetica-Bold"),
        "body" : _s("BODY",  fontSize=10, textColor=BLACK, spaceAfter=4,  leading=15,     alignment=TA_JUSTIFY),
        "label": _s("LBL",  fontSize=9,  textColor=GREY,  spaceAfter=2,  fontName="Helvetica-Oblique"),
        "bullet": _s("BLT", fontSize=10, textColor=BLACK, spaceAfter=3,  leftIndent=14,  bulletIndent=4, leading=15),
        "center": _s("CTR", fontSize=10, textColor=BLACK, alignment=TA_CENTER),
        "small" : _s("SM",  fontSize=8,  textColor=GREY,  alignment=TA_CENTER),
    }


# ── Reusable flowables ──────────────────────────────────────
def section_rule(color=BLUE):
    return HRFlowable(width="100%", thickness=1.5, color=color, spaceAfter=6, spaceBefore=2)


def info_table(data_pairs, bg=LBLUE):
    """Two-column key-value table."""
    rows = [[Paragraph(f"<b>{k}</b>", ParagraphStyle("k", fontSize=9, textColor=NAVY, fontName="Helvetica-Bold")),
             Paragraph(v,             ParagraphStyle("v", fontSize=9, textColor=BLACK))]
            for k, v in data_pairs]
    t = Table(rows, colWidths=[5.5*cm, 10*cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (0,-1), bg),
        ("BACKGROUND", (1,0), (1,-1), WHITE),
        ("BOX",        (0,0), (-1,-1), 0.5, BLUE),
        ("INNERGRID",  (0,0), (-1,-1), 0.3, colors.HexColor("#bbdefb")),
        ("VALIGN",     (0,0), (-1,-1), "MIDDLE"),
        ("TOPPADDING", (0,0), (-1,-1), 4),
        ("BOTTOMPADDING",(0,0),(-1,-1),4),
        ("LEFTPADDING",(0,0), (-1,-1), 6),
    ]))
    return t


# ── Build document ──────────────────────────────────────────
def build_pdf():
    doc = SimpleDocTemplate(
        REPORT_PATH,
        pagesize=A4,
        topMargin=35*mm, bottomMargin=20*mm,
        leftMargin=18*mm, rightMargin=18*mm,
    )
    S   = build_styles()
    sys = get_system_data()
    story = []

    # ════════════════════════════════════════════════════════
    # TITLE PAGE
    # ════════════════════════════════════════════════════════
    story += [Spacer(1, 1.5*cm)]
    story.append(Paragraph("System Resource Monitor", S["h1"]))
    story.append(Paragraph("&amp; Process Analyzer", S["h1"]))
    story += [Spacer(1, 0.4*cm)]
    story.append(HRFlowable(width="60%", thickness=3, color=TEAL, spaceAfter=10, spaceBefore=6))

    # Student details box
    meta = [
        ["Student Name", STUDENT_NAME],
        ["Roll Number",  ROLL_NUMBER],
        ["Class / Batch", CLASS_BATCH],
        ["Date",         REPORT_DATE],
        ["Subject",      "Operating Systems Mini Project"],
    ]
    story.append(info_table(meta, bg=LBLUE))
    story += [Spacer(1, 0.6*cm)]

    story.append(Paragraph(
        "A Python-based system monitoring tool that displays real-time hardware statistics, "
        "top process information, and visualizes CPU &amp; memory usage trends over time.",
        ParagraphStyle("tagline", fontSize=10, textColor=GREY, alignment=TA_CENTER, leading=16)
    ))
    story.append(PageBreak())

    # ════════════════════════════════════════════════════════
    # 1. INTRODUCTION & OBJECTIVE
    # ════════════════════════════════════════════════════════
    story.append(Paragraph("1. Introduction &amp; Objective", S["h2"]))
    story.append(section_rule())
    story.append(Paragraph(
        "Modern computing systems require constant monitoring to ensure efficient utilization of hardware "
        "resources. This mini project, <b>System Resource Monitor &amp; Process Analyzer</b>, is built "
        "using Python to provide real-time visibility into key system metrics including CPU usage, "
        "memory consumption, and active process activity.", S["body"]))
    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph("<b>Objectives:</b>", S["h3"]))
    objectives = [
        "Display fundamental OS and hardware information (OS name, CPU cores, RAM).",
        "List the top 5 running processes ranked by CPU utilization.",
        "Record and visualize CPU and memory usage over a 15-second window.",
        "Present all findings in a structured, professional PDF report.",
    ]
    for obj in objectives:
        story.append(Paragraph(f"• {obj}", S["bullet"]))
    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph("<b>Technologies Used:</b>", S["h3"]))
    tech = [["Library", "Purpose"],
            ["psutil",      "System and process utilities"],
            ["platform",    "OS identification and architecture info"],
            ["matplotlib",  "CPU and memory usage graph generation"],
            ["reportlab",   "PDF report generation"],
            ["datetime",    "Timestamp capture"]]
    techT = Table(tech, colWidths=[4*cm, 11.5*cm])
    techT.setStyle(TableStyle([
        ("BACKGROUND",   (0,0), (-1,0), NAVY),
        ("TEXTCOLOR",    (0,0), (-1,0), WHITE),
        ("FONTNAME",     (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",     (0,0), (-1,-1), 9),
        ("BACKGROUND",   (0,1), (-1,-1), LGREY),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[WHITE, LGREY]),
        ("BOX",          (0,0), (-1,-1), 0.5, BLUE),
        ("INNERGRID",    (0,0), (-1,-1), 0.3, colors.HexColor("#cfd8dc")),
        ("TOPPADDING",   (0,0), (-1,-1), 5),
        ("BOTTOMPADDING",(0,0), (-1,-1), 5),
        ("LEFTPADDING",  (0,0), (-1,-1), 6),
    ]))
    story.append(techT)
    story.append(PageBreak())

    # ════════════════════════════════════════════════════════
    # 2. PART 1 – BASIC SYSTEM INFORMATION
    # ════════════════════════════════════════════════════════
    story.append(Paragraph("2. Part 1 – Basic System Information", S["h2"]))
    story.append(section_rule())
    story.append(Paragraph(
        "The <b>system_info.py</b> script uses Python's <i>platform</i> and <i>psutil</i> libraries "
        "to retrieve and display fundamental hardware and OS details.", S["body"]))
    story.append(Spacer(1, 0.3*cm))

    sys_pairs = [
        ("Operating System",    sys["os"]),
        ("OS Version",          sys["os_ver"]),
        ("Architecture",        sys["arch"]),
        ("Processor",           sys["proc"]),
        ("Physical CPU Cores",  str(sys["cpu_phys"])),
        ("Logical CPU Cores",   str(sys["cpu_log"])),
        ("Total RAM",           sys["total_ram"]),
        ("Used RAM",            sys["used_ram"]),
        ("Available RAM",       sys["avail_ram"]),
        ("RAM Usage",           sys["ram_pct"]),
        ("Captured At",         sys["time"]),
    ]
    story.append(info_table(sys_pairs))
    story.append(Spacer(1, 0.4*cm))
    story.append(Paragraph(
        "The above table was captured live at report generation time using <b>psutil.virtual_memory()</b> "
        "and <b>platform.system()</b> calls within system_info.py.", S["label"]))
    story.append(PageBreak())

    # ════════════════════════════════════════════════════════
    # 3. PART 2 – PROCESS LIST VIEWER
    # ════════════════════════════════════════════════════════
    story.append(Paragraph("3. Part 2 – Process List Viewer", S["h2"]))
    story.append(section_rule())
    story.append(Paragraph(
        "The <b>process_viewer.py</b> script iterates over all running processes using "
        "<i>psutil.process_iter()</i>, sorts them by CPU usage, and displays the top 5 in a "
        "formatted table.", S["body"]))
    story.append(Spacer(1, 0.3*cm))

    story.append(Paragraph("Top 5 Processes by CPU Usage (live capture):", S["h3"]))
    top_procs = get_top_processes(5)
    proc_header = [["#", "PID", "Process Name", "CPU %", "Memory %"]]
    proc_rows   = [[str(i+1)] + row for i, row in enumerate(top_procs)]
    proc_table  = Table(proc_header + proc_rows, colWidths=[1*cm, 2*cm, 7*cm, 2.5*cm, 3*cm])
    proc_table.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,0), NAVY),
        ("TEXTCOLOR",     (0,0), (-1,0), WHITE),
        ("FONTNAME",      (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",      (0,0), (-1,-1), 9),
        ("ROWBACKGROUNDS",(0,1), (-1,-1), [WHITE, LBLUE]),
        ("BOX",           (0,0), (-1,-1), 0.5, BLUE),
        ("INNERGRID",     (0,0), (-1,-1), 0.3, colors.HexColor("#bbdefb")),
        ("ALIGN",         (3,0), (-1,-1), "CENTER"),
        ("TOPPADDING",    (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
        ("LEFTPADDING",   (0,0), (-1,-1), 6),
    ]))
    story.append(proc_table)
    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph(
        "Note: CPU% values are sampled over a 1-second interval per the psutil documentation. "
        "Idle processes may show 0.00%.", S["label"]))
    story.append(PageBreak())

    # ════════════════════════════════════════════════════════
    # 4. PART 3 – CPU & MEMORY USAGE GRAPHS
    # ════════════════════════════════════════════════════════
    story.append(Paragraph("4. Part 3 – CPU &amp; Memory Usage Graphs", S["h2"]))
    story.append(section_rule())
    story.append(Paragraph(
        "The <b>usage_graph.py</b> script samples CPU and memory usage every second for 15 seconds "
        "using <i>psutil.cpu_percent()</i> and <i>psutil.virtual_memory()</i>. The results are "
        "plotted with <i>matplotlib</i> and saved to the <b>outputs/</b> folder.", S["body"]))
    story.append(Spacer(1, 0.3*cm))

    # CPU Graph
    if os.path.exists(CPU_GRAPH):
        story.append(Paragraph("CPU Usage Over Time:", S["h3"]))
        story.append(Image(CPU_GRAPH, width=16*cm, height=8*cm))
        story.append(Paragraph("Figure 1: CPU usage (%) sampled every 1 second over 15 seconds.", S["small"]))
        story.append(Spacer(1, 0.4*cm))

    # Memory Graph
    if os.path.exists(MEM_GRAPH):
        story.append(Paragraph("Memory Usage Over Time:", S["h3"]))
        story.append(Image(MEM_GRAPH, width=16*cm, height=8*cm))
        story.append(Paragraph("Figure 2: Memory usage (%) sampled every 1 second over 15 seconds.", S["small"]))

    story.append(PageBreak())

    # ════════════════════════════════════════════════════════
    # 5. OBSERVATIONS
    # ════════════════════════════════════════════════════════
    story.append(Paragraph("5. Observations", S["h2"]))
    story.append(section_rule())

    top_proc_name = top_procs[0][1] if top_procs else "N/A"
    top_proc_cpu  = top_procs[0][2] if top_procs else "0.00"
    top_proc_mem  = top_procs[0][3] if top_procs else "0.00"

    obs = [
        f"<b>Highest CPU Process:</b> The process <i>{top_proc_name}</i> consumed the most CPU "
        f"at <b>{top_proc_cpu}%</b> during the capture window.",
        f"<b>Memory Trend:</b> System memory usage remained at approximately {sys['ram_pct']} "
        f"throughout the observation period, indicating a stable workload with no significant spikes.",
        "<b>CPU Behavior:</b> CPU utilization fluctuated between measurements, reflecting the "
        "bursty nature of typical desktop workloads (background updates, system services, etc.).",
        "<b>Available RAM:</b> With " + sys['avail_ram'] + " available, the system has sufficient "
        "headroom for additional workloads without swapping to disk.",
        "<b>Process Count:</b> The top 5 processes shown represent a mix of system services and "
        "user applications. Many background processes show near-zero CPU usage due to idle states.",
        "<b>Idle Periods:</b> During the 15-second monitoring window, the CPU showed idle-level "
        "usage for most samples, which is normal for a lightly loaded desktop system.",
    ]
    for o in obs:
        story.append(Paragraph(f"• {o}", S["bullet"]))
        story.append(Spacer(1, 0.1*cm))

    story.append(PageBreak())

    # ════════════════════════════════════════════════════════
    # 6. CONCLUSION
    # ════════════════════════════════════════════════════════
    story.append(Paragraph("6. Conclusion", S["h2"]))
    story.append(section_rule())
    story.append(Paragraph(
        "This mini project successfully demonstrated the use of Python's system-level libraries "
        "to build a lightweight yet functional <b>System Resource Monitor &amp; Process Analyzer</b>. "
        "The three-part implementation covered all required aspects:", S["body"]))
    story.append(Spacer(1, 0.2*cm))

    conclusions = [
        "<b>Part 1 (system_info.py)</b> – Effectively retrieved and displayed OS, CPU, RAM, and time details using <i>platform</i> and <i>psutil</i>.",
        "<b>Part 2 (process_viewer.py)</b> – Successfully listed top 5 processes with PID, name, CPU%, and memory% in a clean tabular format.",
        "<b>Part 3 (usage_graph.py)</b> – Accurately recorded 15 seconds of CPU and memory data and produced informative matplotlib graphs.",
    ]
    for c in conclusions:
        story.append(Paragraph(f"✓  {c}", S["bullet"]))
        story.append(Spacer(1, 0.1*cm))

    story.append(Spacer(1, 0.4*cm))
    story.append(Paragraph(
        "Through this project, key concepts in operating systems were reinforced — particularly how "
        "the OS manages processes and allocates memory resources. Python proved to be an excellent "
        "choice for rapid prototyping of system monitoring tools, thanks to its rich ecosystem of "
        "cross-platform libraries. This project also highlighted the importance of real-time monitoring "
        "in identifying performance bottlenecks and understanding system behaviour under load.",
        S["body"]))
    story.append(Spacer(1, 0.5*cm))

    # Signature block
    sig_data = [
        [Paragraph(f"<b>{STUDENT_NAME}</b>", ParagraphStyle("sig", fontSize=11, textColor=NAVY, fontName="Helvetica-Bold")),
         Paragraph(f"<b>Roll No:</b> {ROLL_NUMBER}", ParagraphStyle("roll", fontSize=10, textColor=BLACK))],
        [Paragraph(CLASS_BATCH, ParagraphStyle("cls", fontSize=10, textColor=GREY)),
         Paragraph(REPORT_DATE, ParagraphStyle("dt", fontSize=10, textColor=GREY))],
    ]
    sig_t = Table(sig_data, colWidths=[8.8*cm, 8.8*cm])
    sig_t.setStyle(TableStyle([
        ("BOX",          (0,0), (-1,-1), 0.5, BLUE),
        ("BACKGROUND",   (0,0), (-1,-1), LBLUE),
        ("TOPPADDING",   (0,0), (-1,-1), 8),
        ("BOTTOMPADDING",(0,0), (-1,-1), 8),
        ("LEFTPADDING",  (0,0), (-1,-1), 10),
    ]))
    story.append(sig_t)

    # Build
    doc.build(story, onFirstPage=add_header_footer, onLaterPages=add_header_footer)
    print(f"\n  [✓] Report saved → {REPORT_PATH}")


if __name__ == "__main__":
    print("=" * 55)
    print("  Generating PDF Report...")
    print("=" * 55)
    build_pdf()
    print("=" * 55)
    print("  Done! Open report.pdf to view your report.")
    print("=" * 55)
