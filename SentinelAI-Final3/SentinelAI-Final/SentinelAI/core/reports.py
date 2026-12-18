"""CSV and PDF exports."""
from __future__ import annotations

import io

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from .config import APP_NAME

NAVY, BLUE, INK, MUTED, LINE = (colors.HexColor(h) for h in ("#0a1330", "#2f6bff", "#16213f", "#5b6786", "#d9e0f2"))


def predictions_csv(table: pd.DataFrame) -> bytes:
    cols = ["id", "source_ip", "destination_ip", "proto", "service", "prediction", "confidence", "category", "severity", "risk"]
    out = table[[c for c in cols if c in table.columns]].rename(columns={
        "id": "Record", "source_ip": "Source IP", "destination_ip": "Destination IP", "proto": "Protocol",
        "service": "Service", "prediction": "Prediction", "confidence": "Confidence (%)", "category": "Attack Category",
        "severity": "Severity", "risk": "Severity Score",
    })
    return out.to_csv(index=False).encode("utf-8")


def _kv_table(rows, col_widths):
    t = Table(rows, colWidths=col_widths)
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (0, -1), "Helvetica"), ("FONTNAME", (1, 0), (1, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 10), ("TEXTCOLOR", (0, 0), (0, -1), MUTED), ("TEXTCOLOR", (1, 0), (1, -1), INK),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [colors.white, colors.HexColor("#f4f7ff")]),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINE), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
    ]))
    return t


def build_pdf(summary: dict, metrics: dict) -> bytes:
    """Create the analysis report as a PDF and return its bytes."""
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                            title=f"{APP_NAME} - Cyber Threat Detection Report", author=APP_NAME)
    ss = getSampleStyleSheet()
    h1 = ParagraphStyle("h1", parent=ss["Title"], fontName="Helvetica-Bold", fontSize=22, textColor=colors.white, alignment=TA_LEFT, leading=26)
    sub = ParagraphStyle("sub", parent=ss["Normal"], fontName="Helvetica", fontSize=10, textColor=colors.HexColor("#b7c4ea"))
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=13, textColor=NAVY, spaceBefore=14, spaceAfter=6)
    body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=10, leading=15, textColor=INK)

    band = Table([[Paragraph(f"{APP_NAME} - Cyber Threat Detection Report", h1)],
                  [Paragraph(f"File: {summary['file_name']}   |   Generated: {summary['analysed_at']}", sub)]],
                 colWidths=[doc.width])
    band.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), NAVY), ("LEFTPADDING", (0, 0), (-1, -1), 14),
                              ("TOPPADDING", (0, 0), (0, 0), 14), ("BOTTOMPADDING", (0, -1), (-1, -1), 14)]))

    verdict = ("High" if summary["attack_pct"] >= 40 else "Moderate" if summary["attack_pct"] >= 15 else "Low")
    story = [band, Spacer(1, 10),
             Paragraph("Executive summary", h2),
             Paragraph(f"SentinelAI analysed <b>{summary['total']:,}</b> network traffic records and flagged "
                       f"<b>{summary['attacks']:,}</b> ({summary['attack_pct']}%) as potential attacks. "
                       f"The overall threat level of this capture is <b>{verdict}</b>.", body)]

    story += [Paragraph("Detection results", h2), _kv_table([
        ["Total records", f"{summary['total']:,}"],
        ["Normal traffic", f"{summary['normal']:,} ({summary['normal_pct']}%)"],
        ["Detected attacks", f"{summary['attacks']:,} ({summary['attack_pct']}%)"],
        ["Average confidence", f"{summary['avg_confidence']}%"],
        *([["Threat level", f"{summary['threat_level']} (score {summary['threat_score']} / 100)"]] if "threat_level" in summary else []),
        *([["Critical / High severity attacks", f"{summary['severity_counts']['Critical']:,} / {summary['severity_counts']['High']:,}"]] if "severity_counts" in summary else []),
        ["Attacks with confidence of 95% or more", f"{summary['high_conf_attacks']:,}"],
        ["Processing time", f"{summary['seconds']} s"],
    ], [doc.width * .6, doc.width * .4])]

    if summary["categories"]:
        rows = [["Attack category", "Records", "Share of attacks"]] + [
            [k, f"{v:,}", f"{100 * v / summary['attacks']:.1f}%"] for k, v in summary["categories"].items()]
        t = Table(rows, colWidths=[doc.width * .5, doc.width * .25, doc.width * .25])
        t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), BLUE), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                               ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"), ("FONTSIZE", (0, 0), (-1, -1), 10),
                               ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f4f7ff")]),
                               ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINE), ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
                               ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
        story += [Paragraph("Attack categories", h2), t]

    model_rows = [
        ["Algorithm", f"Random Forest ({metrics.get('n_trees', 100)} trees) + category forest"],
        ["Training data", metrics["source"]],
        ["Features used", str(metrics["n_features"])],
        ["Hold-out accuracy", f"{metrics['accuracy'] * 100:.2f}%"],
        ["Precision / Recall / F1", f"{metrics['precision'] * 100:.1f}% / {metrics['recall'] * 100:.1f}% / {metrics['f1'] * 100:.1f}%"],
    ]
    if summary.get("file_accuracy") is not None:
        model_rows.append(["Accuracy on this file (labels present)", f"{summary['file_accuracy'] * 100:.2f}%"])
    story += [KeepTogether([Paragraph("Model information", h2), _kv_table(model_rows, [doc.width * .45, doc.width * .55])])]

    if metrics.get("top_features"):
        feats = ", ".join(f"{f['name']} ({f['importance'] * 100:.1f}%)" for f in metrics["top_features"][:6])
        story += [Paragraph("Most influential features", h2), Paragraph(feats, body)]
    if summary["missing_features"]:
        story += [Paragraph("Data quality note", h2),
                  Paragraph(f"{len(summary['missing_features'])} expected feature column(s) were absent from the upload and were "
                            "filled with training-set medians: " + ", ".join(summary["missing_features"][:12]) + ".", body)]

    def footer(canvas, d):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(MUTED)
        canvas.drawString(18 * mm, 10 * mm, f"{APP_NAME} - AI-based cyber threat detection")
        canvas.drawRightString(A4[0] - 18 * mm, 10 * mm, f"Page {d.page}")
        canvas.restoreState()

    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    return buf.getvalue()
