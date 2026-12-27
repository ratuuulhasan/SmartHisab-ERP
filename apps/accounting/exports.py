import csv
import re
from datetime import date
from decimal import Decimal
from io import BytesIO
from tempfile import SpooledTemporaryFile
from pathlib import Path
from threading import Lock
from xml.sax.saxutils import escape

from django.http import FileResponse, HttpResponse
from openpyxl import Workbook
from openpyxl.cell import WriteOnlyCell
import reportlab
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import LongTable, Paragraph, SimpleDocTemplate, Spacer, TableStyle

from .templatetags.books_ui import ui

MIME = {"csv":"text/csv; charset=utf-8","xlsx":"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "pdf":"application/pdf"}
CONTROLS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
PDF_LOCK = Lock()


def spreadsheet_cell(value):
    if isinstance(value,(Decimal,int,date)):
        return value
    text = CONTROLS.sub("",str(value))
    if text.startswith(("\t","\r","\n")) or text.lstrip().startswith(("=","+","-","@")):
        return "'"+text
    return text


def workbook_rows(title,scope,tables):
    yield [title]
    yield list(scope)
    for table in tables:
        yield []
        yield [ui(table["title"])]
        yield [ui(h) for h in table["headings"]]
        for row in table["rows"]:
            yield [ui(row[0]),row[1]] if table["headings"]==["Metric","BDT"] else row


def pdf(title,scope,tables):
    if "BooksLatin" not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(TTFont("BooksLatin",Path(reportlab.__file__).parent/"fonts"/"Vera.ttf"))
        pdfmetrics.registerFont(TTFont("BooksBangla",Path(__file__).with_name("fonts")/"NotoSansBengali-Regular.ttf"))
    style = ParagraphStyle("cell",fontName="BooksLatin",fontSize=8,leading=13,shaping=True)
    def paragraph(value):
        runs = re.split(r"([\u0980-\u09ff\u200c\u200d]+)",CONTROLS.sub("",str(value)))
        return Paragraph("".join(f'<font name="BooksBangla">{escape(run)}</font>' if i%2 else escape(run)
                                 for i,run in enumerate(runs)),style)
    def cell(value, width):
        # ReportLab draws single-line strings directly. Retain shaping, escaping
        # and wrapping for everything except short, fitting ASCII tokens.
        text = str(value)
        if (re.fullmatch(r"[0-9a-zA-Z_.:/+-]{1,64}", text)
                and pdfmetrics.stringWidth(text, style.fontName, style.fontSize) <= width - 12):
            return text
        return paragraph(text)

    stream = BytesIO()
    doc = SimpleDocTemplate(stream,pagesize=landscape(A4),leftMargin=24,rightMargin=24,topMargin=28,bottomMargin=28,title=title)
    story = [paragraph(title),paragraph(" · ".join(map(str,scope)))]
    for table in tables:
        story.extend([Spacer(1,10),paragraph(ui(table["title"]))])
        headings = [paragraph(ui(h)) for h in table["headings"]]
        width = doc.width / len(headings)
        data = [headings, *([cell(ui(x) if table["headings"] == ["Metric", "BDT"] and i == 0 else x, width)
                             for i, x in enumerate(row)] for row in table["rows"])]
        grid = LongTable(data,repeatRows=1,colWidths=[width]*len(headings),splitInRow=1)
        grid.setStyle(TableStyle([("FONT", (0, 0), (-1, -1), style.fontName, style.fontSize, style.leading),
                                  ("VALIGN",(0,0),(-1,-1),"TOP"),("BACKGROUND",(0,0),(-1,0),colors.HexColor("#f4e6e9")),
                                  ("LINEBELOW",(0,0),(-1,-1),0.25,colors.lightgrey)]))
        story.append(grid)
    doc.build(story)
    return stream.getvalue()


BUFFER_LIMIT = 512 * 1024


def buffered_response(mime, write):
    # Finish the snapshot before sending any bytes. FileResponse owns large files.
    stream = SpooledTemporaryFile(max_size=BUFFER_LIMIT, mode="w+b")
    try:
        write(stream)
        size = stream.tell()
        stream.seek(0)
        if size > BUFFER_LIMIT:
            return FileResponse(stream, content_type=mime)
        response = HttpResponse(stream.read(), content_type=mime)
    except Exception:
        stream.close()
        raise
    stream.close()
    return response


class CsvSink:
    def __init__(self, stream):
        self.stream = stream

    def write(self, text):
        self.stream.write(text.encode("utf-8"))


def write_sheet(stream, fmt, rows):
    if fmt == "csv":
        stream.write(b"\xef\xbb\xbf")
        writer = csv.writer(CsvSink(stream))
        for row in rows:
            writer.writerow([spreadsheet_cell(value) for value in row])
        return
    book = Workbook(write_only=True)
    sheet = book.create_sheet("Report")
    for row in rows:
        cells = []
        for value in row:
            value = spreadsheet_cell(value)
            if isinstance(value,Decimal) and len(value.as_tuple().digits)>15:
                value = format(value,"f")
            cell = WriteOnlyCell(sheet,value=value)
            if isinstance(value,str):
                cell.data_type = "s"
            cells.append(cell)
        sheet.append(cells)
    book.save(stream)


def download(fmt,kind,title,scope,tables):
    if fmt=="pdf":
        # ReportLab's shared font registry and embedded subsets must not race in threaded WSGI.
        with PDF_LOCK:
            raw = pdf(title,scope,tables)
        response = HttpResponse(raw, content_type=MIME[fmt])
    else:
        response = buffered_response(MIME[fmt], lambda stream: write_sheet(
            stream, fmt, workbook_rows(title, scope, tables)))
    response["Content-Disposition"] = f'attachment; filename="{kind}.{fmt}"'
    response["Cache-Control"] = "private, no-store"
    return response
