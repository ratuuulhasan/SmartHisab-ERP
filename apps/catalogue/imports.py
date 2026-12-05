"""Bounded, read-only product/first-variant previews. Apply jobs belong to Phase 08."""
import csv
import json
from io import BytesIO, StringIO
from zipfile import BadZipFile, ZipFile
from xml.etree.ElementTree import ParseError

from defusedxml.common import DefusedXmlException
from django.core.exceptions import ValidationError
from openpyxl import Workbook, load_workbook
from openpyxl.utils.exceptions import InvalidFileException
from openpyxl.worksheet.datavalidation import DataValidation

from .forms import NewProductForm
from .models import Brand, Category, Kind, Option, Unit
from .services import component_rows, validate_variant

HEADERS = ("name","kind","unit","category","brand","sku","barcode","retail","minimum","options","components")
MAX_ROWS = 500


def template(fmt):
    if fmt == "csv":
        text = StringIO()
        csv.writer(text).writerow(HEADERS)
        return text.getvalue().encode("utf-8-sig")
    book = Workbook()
    sheet = book.active
    sheet.title = "Products"
    sheet.append(HEADERS)
    sheet.freeze_panes = "A2"
    types = DataValidation(type="list", formula1='"simple,variable,service,combo"', showErrorMessage=True)
    sheet.add_data_validation(types)
    types.add("B2:B501")
    for column in ("F","G"):
        for index in range(2, MAX_ROWS+2):
            sheet[f"{column}{index}"].number_format = "@"
    output = BytesIO()
    book.save(output)
    return output.getvalue()


def xlsx_rows(raw):
    with ZipFile(BytesIO(raw)) as archive:
        items = archive.infolist()
        if len(items) > 100 or sum(i.file_size for i in items) > 8*1024**2:
            raise ValidationError("Workbook exceeds the expanded size limit.")
        if any("vbaProject" in i.filename or "externalLinks" in i.filename for i in items):
            raise ValidationError("Use a workbook without macros or external links.")
    book = load_workbook(BytesIO(raw), read_only=True, data_only=False, keep_links=False)
    try:
        if book.sheetnames != ["Products"]:
            raise ValidationError("Use the single Products worksheet from the template.")
        sheet = book.active
        sheet.reset_dimensions()
        for row in sheet.iter_rows():
            if len(row) > len(HEADERS):
                raise ValidationError("The workbook contains extra columns.")
            if any(cell.data_type in ("f","e") for cell in row):
                raise ValidationError("Formula and error cells are not supported.")
            if any(len(row)>idx and row[idx].value is not None and not isinstance(row[idx].value,str) for idx in (5,6)):
                raise ValidationError("Store SKU and barcode as text to preserve leading zeroes.")
            yield [str(cell.value) if cell.value is not None else "" for cell in row]
    finally:
        book.close()


def read_rows(upload):
    if upload.size > 2*1024**2:
        raise ValidationError("Upload at most 2 MiB.")
    raw = upload.read()
    ext = upload.name.rsplit(".",1)[-1].lower()
    try:
        if ext == "xlsx":
            rows = xlsx_rows(raw)
        elif ext == "csv":
            rows = csv.reader(StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
        else:
            raise ValidationError("Choose a CSV or XLSX template.")
        if tuple(next(rows, [])) != HEADERS:
            raise ValidationError("The template header does not match.")
        for number, cells in enumerate(rows, 2):
            if number > MAX_ROWS+1 or len(cells) > len(HEADERS):
                raise ValidationError("The template exceeds its row or column limit.")
            if any(cells):
                yield number, dict(zip(HEADERS, cells + [""]*(len(HEADERS)-len(cells))))
    except (BadZipFile, InvalidFileException, UnicodeError, csv.Error, KeyError, ValueError, ParseError,
            DefusedXmlException, OSError, OverflowError) as exc:
        raise ValidationError("Malformed spreadsheet or invalid text encoding.") from exc


def named(model, ctx, name):
    if not name:
        return ""
    row = model.objects.filter(business=ctx.business, name=name).first()
    if row is None:
        raise ValidationError(f"Unknown {model._meta.verbose_name}: {name}")
    return row.pk


def preview(ctx, upload):
    results = []
    skus, barcodes = set(), set()
    for number, row in read_rows(upload):
        messages = []
        try:
            for field, model in (("unit",Unit),("brand",Brand),("category",Category)):
                row[field] = named(model, ctx, row[field])
            options = json.loads(row["options"] or "{}")
            if not isinstance(options,dict) or not all(isinstance(k,str) and isinstance(v,str) for k,v in options.items()):
                raise ValidationError("Options must be an object of attribute names and values.")
            ids = []
            for attr, value in options.items():
                opt = Option.objects.filter(business=ctx.business, attribute__name=attr, name=value).first()
                if not opt:
                    raise ValidationError(f"Unknown option: {attr} / {value}")
                ids.append(opt.pk)
            row["options"] = ids
            row["components"] = row["components"].replace(";", "\n")
            form = NewProductForm(row, ctx=ctx)
            if not form.is_valid():
                raise ValidationError([f"{field}: {msg}" for field, errors in form.errors.items() for msg in errors])
            data = form.cleaned_data
            validate_variant(ctx, data["kind"], data)
            component_rows(ctx, data)
            if data["sku"] in skus or data["barcode"] in barcodes:
                raise ValidationError("Duplicate SKU or barcode in this file.")
            skus.add(data["sku"])
            barcodes.add(data["barcode"])
        except ValidationError as exc:
            messages = exc.messages
        except (ValueError, RecursionError):
            messages = ["Invalid options JSON."]
        results.append((number, messages))
    if not results:
        raise ValidationError("Add at least one product row.")
    return results
