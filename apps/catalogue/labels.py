import base64
from io import BytesIO

from barcode import Code128
from barcode.writer import SVGWriter
import qrcode


def label_image(code, style):
    if style == "qr":
        output = BytesIO()
        qrcode.make(code).save(output, format="PNG")
        data, mime = output.getvalue(), "image/png"
    else:
        data = Code128(code, writer=SVGWriter()).render({"write_text": False, "quiet_zone": 3,
                                                       "module_height": 12, "module_width": .3})
        mime = "image/svg+xml"
    return f"data:{mime};base64," + base64.b64encode(data).decode("ascii")
