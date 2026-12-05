# Dependency inventory
Reviewed on 2026-12-05 using installed distribution metadata, package license files and PyPI version metadata. Compatibility was exercised together on Windows x64, Python 3.13.17, Django 5.2 and PostgreSQL 19.0. The PyPI vulnerability list was empty for each exact version below at review time. Repeat this check before release. Python 3.12 has a conditional typing dependency and has not been run here.

|Package and upstream release metadata|Use|License|
|---|---|---|
|[Django 5.2.20](https://pypi.org/project/Django/5.2.20/)|Framework|BSD-3-Clause|
|[djangorestframework 3.18.3](https://pypi.org/project/djangorestframework/3.18.3/)|Session API|BSD-3-Clause|
|[psycopg 3.3.9](https://pypi.org/project/psycopg/3.3.9/)|PostgreSQL client|LGPL-3.0-only|
|[asgiref 3.13.0](https://pypi.org/project/asgiref/3.13.0/)|Framework dependency|BSD-3-Clause|
|[sqlparse 0.6.1](https://pypi.org/project/sqlparse/0.6.1/)|SQL parsing|BSD-3-Clause|
|[tzdata 2026.6](https://pypi.org/project/tzdata/2026.6/)|Timezone database|Apache-2.0, includes IANA data|
|[typing_extensions 4.15.0](https://pypi.org/project/typing_extensions/4.15.0/)|Python 3.12 only|PSF-2.0|
|[pytest 9.2.0](https://pypi.org/project/pytest/9.2.0/)|Testing|MIT|
|[pytest-django 4.14.0](https://pypi.org/project/pytest-django/4.14.0/)|Django test configuration|BSD-3-Clause|
|[iniconfig 2.3.1](https://pypi.org/project/iniconfig/2.3.1/)|Testing|MIT|
|[packaging 26.4](https://pypi.org/project/packaging/26.4/)|Testing|Apache-2.0 OR BSD-2-Clause|
|[pluggy 1.7.0](https://pypi.org/project/pluggy/1.7.0/)|Testing|MIT|
|[Pygments 2.21.0](https://pypi.org/project/Pygments/2.21.0/)|Test output|BSD-2-Clause|
|[colorama 0.4.6](https://pypi.org/project/colorama/0.4.6/)|Windows qrcode dependency and test output|BSD-3-Clause|
|[Pillow 13.0.0](https://pypi.org/project/Pillow/13.0.0/)|Image decoding and sanitization|MIT-CMU, retain bundled library notices|
|[python-barcode 0.16.1](https://pypi.org/project/python-barcode/0.16.1/)|Code 128 labels|MIT|
|[qrcode 8.2](https://pypi.org/project/qrcode/8.2/)|QR labels|BSD-3-Clause|
|[openpyxl 3.1.5](https://pypi.org/project/openpyxl/3.1.5/)|Excel previews and templates|MIT|
|[et-xmlfile 2.0.0](https://pypi.org/project/et-xmlfile/2.0.0/)|Excel XML writer|MIT|
|[defusedxml 0.7.1](https://pypi.org/project/defusedxml/0.7.1/)|Restricted XML parsing|PSF|

Browser acceptance dependencies reviewed 2026-12-05 are pinned in scripts/package-lock.json and used locally. Preserve upstream copyright and license texts and applicable Apache notices if redistributing the test tools.

|Package|Use|License|
|---|---|---|
|[@zxing/library 0.23.0](https://www.npmjs.com/package/@zxing/library/v/0.23.0)|Decode printed label images|Apache-2.0|
|[@zxing/text-encoding 0.9.0](https://www.npmjs.com/package/@zxing/text-encoding/v/0.9.0)|Optional reader dependency|Unlicense OR Apache-2.0|
|[ts-custom-error 3.3.1](https://www.npmjs.com/package/ts-custom-error/v/3.3.1)|Decoder error classes|MIT|

Dependencies remain separately installed and replaceable. Preserve upstream copyright, redistribution conditions, license files and notices when packaging. Psycopg uses the host libpq and retains its LGPL license and source availability obligations on redistribution. The repository distributes application source and requirement pins; hosting provides the Python interpreter and PostgreSQL client/server. Review hosted and redistributed artifacts separately at the release gate.
