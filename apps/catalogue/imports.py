"""Bounded product imports with a reviewed dry run and atomic apply."""
import csv
import json
from io import BytesIO, StringIO
from zipfile import BadZipFile, ZipFile
from xml.etree.ElementTree import ParseError

from defusedxml.common import DefusedXmlException
from django.core.exceptions import ValidationError
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from apps.tenants.models import AccessEvent
from openpyxl import Workbook, load_workbook
from openpyxl.utils.exceptions import InvalidFileException
from openpyxl.worksheet.datavalidation import DataValidation

from .forms import NewProductForm
from .models import Brand, Category, Option, ProductImport, Unit
from .services import component_rows, validate_variant, context, _apply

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
        names = [item.filename.casefold() for item in items]
        if len(set(names)) != len(names) or any(item.flag_bits & 1 for item in items):
            raise ValidationError("Use a workbook with unique, unencrypted parts.")
        if any("vbaproject" in name or "externallinks" in name for name in names):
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
    raw = upload.read(2*1024**2 + 1)
    if len(raw) > 2*1024**2:
        raise ValidationError("Upload at most 2 MiB.")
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


def validate_rows(ctx, rows):
    results = []
    cleaned = []
    skus, barcodes = set(), set()
    for number, original in rows:
        row = dict(original)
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
            cleaned.append(data)
        except ValidationError as exc:
            messages = exc.messages
        except (ValueError, RecursionError):
            messages = ["Invalid options JSON."]
        results.append((number, messages))
    if not results:
        raise ValidationError("Add at least one product row.")
    return results, cleaned


def preview(ctx, upload):
    return validate_rows(ctx, read_rows(upload))[0]


@transaction.atomic
def stage(user, session, business, upload):
    ctx = context(user, session, business, "product.import", "write", lock=True)
    rows = list(read_rows(upload))
    results, _ = validate_rows(ctx, rows)
    if not ctx.branch:
        return None, results
    errors = [r for r in results if r[1]]
    batch = ProductImport.objects.create(business=ctx.business, branch=ctx.branch, actor=user,
        rows=[] if errors else rows, errors=errors, state="invalid" if errors else "ready", count=len(rows))
    return batch, results


@transaction.atomic
def apply_batch(user, session, business, pk):
    ctx = context(user, session, business, "product.import", "write", lock=True)
    if not ctx.allows("product.edit") or not ctx.branch:
        raise PermissionDenied
    batch = get_object_or_404(ProductImport.objects.select_for_update(), business=ctx.business,
                              branch=ctx.branch, actor=user, pk=pk)
    if batch.state != "ready":
        return batch
    results, cleaned = validate_rows(ctx, batch.rows)
    batch.errors = [r for r in results if r[1]]
    if batch.errors:
        batch.state = "invalid"
    else:
        for data in cleaned:
            _apply(ctx, "create", data, None)
        batch.state = "applied"
        batch.applied = timezone.now()
        AccessEvent.objects.create(business=ctx.business,actor=user,action="product.import",target_id=batch.pk)
    batch.rows = []
    batch.save(update_fields=["state","errors","applied","rows"])
    return batch
