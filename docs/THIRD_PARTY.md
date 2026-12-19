# Dependency inventory

P22-03 · 2026-12-19 · [PyOTP upstream](https://github.com/pyauth/pyotp) supports Python 3.10+ for this release. PyPI JSON reported no listed vulnerabilities or withdrawn artifacts for 2.12.5 at review. Verified the Windows development install against wheel SHA-256 c1048a63b47a22bf59baa322f7799f0cac8fcf509d411fd1ca92dce0b087c827. Preserve the [MIT notice](licenses/PyOTP-2.12.5.txt) in commercial distributions. No additional runtime dependency. Recheck before redistribution.

P21-01 · 2026-12-14 · Matched 23 inventory pins and all 22 applicable installed versions. PyPI reported zero listed advisories and zero yanked releases for the pins. The QA npm lock audit and the three direct browser asset advisory checks returned no findings. Four local asset digests matched. Preserve notices and obtain independent distribution review.

P18-01 · 2026-12-14 · No new dependencies. PyPI release JSON reported zero listed vulnerabilities across 23 pins. pip check, npm QA audit, direct npm advisory checks and local browser asset hashes passed. See [limits](SECURITY_AUDIT.md).

P14-10 · 2026-12-13. No new packages or browser assets. Checked 23 pinned releases using PyPI JSON. No yanked release or active advisory was returned. npm audit --prefix scripts --package-lock-only --ignore-scripts reported zero vulnerabilities for the test tool lock. Repeat before distribution and verify bundled notices and commercial terms independently.

## Public browser assets · 2026-12-12

Reviewed exact npm releases and included licenses. npm audit reported zero known vulnerabilities for the temporary two-package install. Recheck advisories before distribution. No production Node runtime.

|Module and upstream|Terms and included notice|SHA-256 of distributed asset|
|---|---|---|
|[Bootstrap 5.3.9](https://github.com/twbs/bootstrap/tree/v5.3.9) grid CSS only|MIT · static/vendor/bootstrap/LICENSE|21566F5E8BAE9539F7711D9708BFC0217F3E8493BDDEE57A80317E67506CD028|
|[htmx.org 2.0.11](https://www.npmjs.com/package/htmx.org/v/2.0.11) minified JS|Zero-Clause BSD · static/vendor/htmx.org/LICENSE|D6FDC75F204E6BDEFA99B69BF1E6D4AC69B8A364F77929F45C13476B4000F717|

## Commercial inventory · 1.0.0-rc.1 · 2026-12-12

This source archive includes project code, exact dependency pins, browser test lockfile, Chart.js with its color dependency notices and Noto Sans Bengali with its OFL text. Verification matched all 23 Python pins to this inventory and the 22 applicable installed versions on Windows Python 3.13. The conditional typing_extensions pin applies to Python 3.12. Both vendored asset digests matched. The Phase 12 advisory review below covers the same pins and lockfile.

For commercial packaging, preserve the notices at the paths below. A binary or bundled environment needs a separate inventory of shipped wheels, linked libraries and their notices, including Pillow codecs, libpq, psycopg and reporting fonts. Python, PostgreSQL, Passenger, GnuPG and the host toolchain are operator-provided. The product owner must approve proprietary distribution terms, customer agreements and license obligations for the actual delivery channel. No customer redistribution license is granted by this inventory.

## Phase 12 review · 2026-12-12

Reviewed PyPI release JSON for all 23 exact production and development pins, including conditional dependencies. Each release reported an empty active vulnerability list and a false yanked flag. The installed environment passed pip check. The browser acceptance package lock returned zero vulnerabilities from npm audit. The locally computed SHA-256 values for Chart.js and Noto Sans Bengali matched the Phase 08 inventory. No package or asset was added. Recheck advisories and distribution notices for the release candidate.

## Phase 08 review · 2026-12-06

The report runtime adds three pinned Python distributions. Their release metadata supported the project interpreter and reported no PyPI advisories at review. Keep distribution license files when packaging. ReportLab's packaged Bitstream Vera font supplies Latin text and carries its own Bitstream Vera notice. The Bengali font and chart bundle are distributed with this repository.

|Release|Use|Redistribution notice|
|---|---|---|
|[ReportLab 5.1.3](https://pypi.org/project/reportlab/5.1.3/)|Server-generated PDFs|BSD, ReportLab Inc.; preserve license.txt and fonts/bitstream-vera-license.txt|
|[charset-normalizer 3.5.3](https://pypi.org/project/charset-normalizer/3.5.3/)|ReportLab dependency|MIT; preserve wheel license|
|[uharfbuzz 0.57.0](https://pypi.org/project/uharfbuzz/0.57.0/)|Bengali text shaping|Apache-2.0; preserve bundled HarfBuzz notices|
|[Chart.js 4.5.1](https://github.com/chartjs/Chart.js/releases/tag/v4.5.1)|Local UMD chart asset|MIT; static/vendor/chartjs/LICENSE.md and color-LICENSE.md for bundled @kurkle/color|
|[Noto Sans Bengali Regular](https://github.com/notofonts/noto-fonts/tree/ffebf8c1ee449e544955a7e813c54f9b73848eac/hinted/ttf/NotoSansBengali)|Embedded Bengali typeface|SIL OFL 1.1; apps/accounting/fonts/OFL.txt|

Chart UMD SHA-256 is 48444a82d4edcb5bec0f1965faacdde18d9c17db3063d042abada2f705c9f54a. Bengali TTF SHA-256 is 6300c5370cd688b0641343de4c786de6d412bb6c578d129dae75e93a0322dcab.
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
|[pyotp 2.12.5](https://pypi.org/project/pyotp/2.12.5/)|Authenticator verification and provisioning URI|MIT|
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
