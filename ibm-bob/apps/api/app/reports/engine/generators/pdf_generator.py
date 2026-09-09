"""
PDF Report Generator for IBM BOB Phase Reporting Engine.
"""

from __future__ import annotations

import io

from app.reports.engine.definitions import UniversalPhaseReportData


class PdfReportGenerator:
    """Generates professional enterprise PDF phase reports."""

    @classmethod
    def generate_pdf(cls, report_data: UniversalPhaseReportData) -> bytes:
        d = report_data
        try:
            from reportlab.lib import colors
            from reportlab.lib.pagesizes import letter
            from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
            from reportlab.platypus import (
                Paragraph,
                SimpleDocTemplate,
                Spacer,
                Table,
                TableStyle,
            )

            buffer = io.BytesIO()
            doc = SimpleDocTemplate(
                buffer,
                pagesize=letter,
                rightMargin=36,
                leftMargin=36,
                topMargin=36,
                bottomMargin=36
            )
            styles = getSampleStyleSheet()

            # Custom styles
            title_style = ParagraphStyle(
                'DocTitle',
                parent=styles['Heading1'],
                fontSize=18,
                leading=22,
                textColor=colors.HexColor('#0284C7'),
                spaceAfter=4,
            )
            subtitle_style = ParagraphStyle(
                'DocSubTitle',
                parent=styles['Normal'],
                fontSize=9,
                leading=12,
                textColor=colors.HexColor('#64748B'),
                spaceAfter=12,
            )
            h2_style = ParagraphStyle(
                'H2Style',
                parent=styles['Heading2'],
                fontSize=12,
                leading=16,
                textColor=colors.HexColor('#0F172A'),
                spaceBefore=10,
                spaceAfter=6,
            )
            body_style = ParagraphStyle(
                'BodyStyle',
                parent=styles['Normal'],
                fontSize=9,
                leading=13,
                textColor=colors.HexColor('#334155'),
            )
            cell_header_style = ParagraphStyle(
                'CellHeader',
                parent=styles['Normal'],
                fontSize=8,
                leading=10,
                textColor=colors.HexColor('#94A3B8'),
                fontName='Helvetica-Bold',
                alignment=1,
            )
            cell_value_style = ParagraphStyle(
                'CellValue',
                parent=styles['Normal'],
                fontSize=11,
                leading=14,
                textColor=colors.HexColor('#38BDF8'),
                fontName='Helvetica-Bold',
                alignment=1,
            )
            cell_text_style = ParagraphStyle(
                'CellText',
                parent=styles['Normal'],
                fontSize=8,
                leading=11,
                textColor=colors.HexColor('#1E293B'),
            )
            cell_text_bold = ParagraphStyle(
                'CellTextBold',
                parent=styles['Normal'],
                fontSize=8,
                leading=11,
                fontName='Helvetica-Bold',
                textColor=colors.HexColor('#0F172A'),
            )

            story = []

            # Header
            story.append(Paragraph(f"IBM BOB — Phase {d.phase_number:02d}: {d.phase_name}", title_style))
            story.append(Paragraph(f"Report ID: {d.report_id} | Generated: {d.generated_at} | Status: <b>{d.status}</b>", subtitle_style))
            story.append(Spacer(1, 6))

            # Metrics Summary Table
            metrics_header = [
                Paragraph("Overall Completion", cell_header_style),
                Paragraph("Implementation", cell_header_style),
                Paragraph("Testing Pass Rate", cell_header_style),
                Paragraph("Total Test Cases", cell_header_style),
            ]
            metrics_vals = [
                Paragraph(f"{d.completion.overall}%", cell_value_style),
                Paragraph(f"{d.completion.implementation}%", cell_value_style),
                Paragraph(f"{d.completion.testing}%", cell_value_style),
                Paragraph(str(d.testing.total_tests), cell_value_style),
            ]
            t_metrics = Table([metrics_header, metrics_vals], colWidths=[135, 135, 135, 135])
            t_metrics.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0F172A')),
                ('BACKGROUND', (0, 1), (-1, 1), colors.HexColor('#1E293B')),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#334155')),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ]))
            story.append(t_metrics)
            story.append(Spacer(1, 12))

            # Executive Summary
            story.append(Paragraph("Executive Summary", h2_style))
            story.append(Paragraph(d.executive_summary, body_style))
            story.append(Spacer(1, 10))

            # Capabilities Table
            story.append(Paragraph("Capability Implementation Status", h2_style))
            cap_table_data = [[
                Paragraph("Capability", cell_text_bold),
                Paragraph("Status", cell_text_bold),
                Paragraph("Required", cell_text_bold),
                Paragraph("Evidence Files", cell_text_bold),
                Paragraph("Tests", cell_text_bold),
            ]]
            for c in d.capabilities:
                status_str = c.status.value if hasattr(c.status, 'value') else str(c.status)
                cap_table_data.append([
                    Paragraph(c.name, cell_text_style),
                    Paragraph(status_str, cell_text_style),
                    Paragraph('Yes' if c.required else 'No', cell_text_style),
                    Paragraph(f"{c.evidence_count} evidence files", cell_text_style),
                    Paragraph(f"{c.test_count} tests", cell_text_style),
                ])

            ct = Table(cap_table_data, colWidths=[170, 90, 60, 110, 110])
            ct.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#F1F5F9')),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
                ('TOPPADDING', (0, 0), (-1, -1), 4),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            story.append(ct)
            story.append(Spacer(1, 10))

            # What has been done
            story.append(Paragraph("What Has Been Done", h2_style))
            for item in d.what_has_been_done:
                story.append(Paragraph(f"• {item}", body_style))
            story.append(Spacer(1, 10))

            # Artifacts
            if d.artifacts:
                story.append(Paragraph("Generated Artifacts & Checksums", h2_style))
                art_table_data = [[
                    Paragraph("Artifact Name", cell_text_bold),
                    Paragraph("Type", cell_text_bold),
                    Paragraph("Location", cell_text_bold),
                    Paragraph("Checksum (SHA-256)", cell_text_bold),
                ]]
                for a in d.artifacts:
                    chk = a.checksum_sha256[:16] + "..." if len(a.checksum_sha256) > 16 else a.checksum_sha256
                    art_table_data.append([
                        Paragraph(a.name, cell_text_style),
                        Paragraph(a.type, cell_text_style),
                        Paragraph(a.location, cell_text_style),
                        Paragraph(chk, cell_text_style),
                    ])

                at = Table(art_table_data, colWidths=[130, 90, 180, 140])
                at.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#F1F5F9')),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
                    ('TOPPADDING', (0, 0), (-1, -1), 4),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
                    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ]))
                story.append(at)

            doc.build(story)
            buffer.seek(0)
            return buffer.getvalue()

        except Exception:
            # High-compatibility valid PDF 1.4 byte generator fallback with dynamic stream & xref offsets
            text_lines = [
                f"IBM BOB - Phase {d.phase_number:02d}: {d.phase_name}",
                f"Status: {d.status} | Overall Completion: {d.completion.overall}%",
                f"Report ID: {d.report_id}",
                f"Generated At: {d.generated_at}",
                f"Executive Summary: {d.executive_summary[:120]}...",
            ]
            
            stream_body = "BT\n/F1 16 Tf\n40 740 Td\n"
            stream_body += f"({text_lines[0]}) Tj\n"
            stream_body += "/F1 11 Tf\n0 -24 Td\n"
            for line in text_lines[1:]:
                # Escape parentheses for raw PDF text stream
                clean_line = line.replace("(", "\\(").replace(")", "\\)")
                stream_body += f"({clean_line}) Tj\n0 -16 Td\n"
            stream_body += "ET\n"

            stream_bytes = stream_body.encode('latin1')
            stream_len = len(stream_bytes)

            obj1 = b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
            obj2 = b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n"
            obj3 = b"3 0 obj\n<< /Type /Page /Parent 2 0 R /Resources << /Font << /F1 4 0 R >> >> /MediaBox [0 0 612 792] /Contents 5 0 R >>\nendobj\n"
            obj4 = b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n"
            obj5 = f"5 0 obj\n<< /Length {stream_len} >>\nstream\n".encode('latin1') + stream_bytes + b"endstream\nendobj\n"

            pdf_header = b"%PDF-1.4\n"
            
            pos1 = len(pdf_header)
            pos2 = pos1 + len(obj1)
            pos3 = pos2 + len(obj2)
            pos4 = pos3 + len(obj3)
            pos5 = pos4 + len(obj4)
            xref_pos = pos5 + len(obj5)

            xref = (
                f"xref\n0 6\n"
                f"0000000000 65535 f \n"
                f"{pos1:010d} 00000 n \n"
                f"{pos2:010d} 00000 n \n"
                f"{pos3:010d} 00000 n \n"
                f"{pos4:010d} 00000 n \n"
                f"{pos5:010d} 00000 n \n"
                f"trailer\n<< /Size 6 /Root 1 0 R >>\n"
                f"startxref\n{xref_pos}\n"
                f"%%EOF\n"
            ).encode('latin1')

            return pdf_header + obj1 + obj2 + obj3 + obj4 + obj5 + xref
