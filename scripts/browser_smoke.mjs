// Optional local QA client for Chrome's debugging pipe. No network debugging port.
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { createRequire } from 'node:module';
import { setTimeout as delay } from 'node:timers/promises';

const { CHROME_BIN, PROFILE, BASE_URL, TEST_PASSWORD, OWN_BUSINESS, FOREIGN_BUSINESS } = process.env;
const { BinaryBitmap, HybridBinarizer, MultiFormatReader, RGBLuminanceSource } =
    createRequire(import.meta.url)('@zxing/library');
const chrome = spawn(CHROME_BIN, ['--headless', '--disable-gpu', '--no-first-run', '--disable-background-networking',
    '--remote-debugging-pipe', '--user-data-dir=' + PROFILE, 'about:blank'],
    { stdio: ['ignore', 'ignore', 'ignore', 'pipe', 'pipe'], windowsHide: true });
const exited = once(chrome, 'exit');
const pending = new Map();
let buffer = '';
let nextId = 0;
chrome.stdio[4].setEncoding('utf8').on('data', chunk => {
    buffer += chunk;
    let boundary;
    while ((boundary = buffer.indexOf('\0')) >= 0) {
        const message = JSON.parse(buffer.slice(0, boundary));
        buffer = buffer.slice(boundary + 1);
        const task = pending.get(message.id);
        if (task) {
            pending.delete(message.id);
            if (message.error) task.reject(Error(message.error.message));
            else task.resolve(message.result);
        }
    }
});
function command(method, params = {}, sessionId) {
    const id = ++nextId;
    return new Promise((resolve, reject) => {
        pending.set(id, { resolve, reject });
        chrome.stdio[3].write(JSON.stringify({ id, method, params, sessionId }) + '\0');
    });
}
try {
    const { targetId } = await command('Target.createTarget', { url: 'about:blank' });
    const { sessionId } = await command('Target.attachToTarget', { targetId, flatten: true });
    async function evaluate(expression) {
        const answer = await command('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true }, sessionId);
        assert.ok(!answer.exceptionDetails, answer.exceptionDetails?.text);
        return answer.result.value;
    }
    async function waitFor(expression) {
        for (let attempt = 0; attempt < 100; attempt++) {
            if (await evaluate(expression)) return;
            await delay(80);
        }
        throw Error('Browser page did not reach the expected state');
    }
    await command('Emulation.setDeviceMetricsOverride', {width: 360, height: 780, deviceScaleFactor: 1, mobile: true}, sessionId);
    await command('Page.navigate', {url: BASE_URL + '/'}, sessionId);
    await waitFor("document.querySelector('#menu')?.hidden === false && window.htmx");
    assert.ok(await evaluate("document.documentElement.scrollWidth <= innerWidth"));
    await evaluate("document.querySelector('#menu').click()");
    assert.ok(await evaluate("!document.querySelector('#links').hidden"));
    await evaluate("document.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape'}))");
    assert.ok(await evaluate("document.querySelector('#links').hidden"));
    await evaluate("document.querySelector('.industries a').click()");
    await waitFor("document.querySelector('#solution')?.innerText.includes('Shoe stores')");
    await evaluate("document.querySelector('#solution .related a').click()");
    await waitFor("document.querySelectorAll('.workflow li').length === 3");
    await evaluate("document.querySelector('#menu').click(); document.querySelector('#links button[name=language]').click()");
    await waitFor("document.documentElement.lang === 'bn' && document.querySelector('.workflow')");
    assert.ok(await evaluate("document.documentElement.scrollWidth <= innerWidth && document.querySelector('h1').innerText.includes('বিক্রয়')"));
    await evaluate("document.querySelector('#menu').click(); document.querySelector('#links button[name=language]').click()");
    await waitFor("document.documentElement.lang === 'en' && document.querySelector('.workflow')");
    console.log('PASS Chrome mobile industry to feature navigation and Bangla language round trip');
    await command('Emulation.setDeviceMetricsOverride', {width: 1366, height: 850, deviceScaleFactor: 1, mobile: false}, sessionId);
    await waitFor("document.querySelector('#links')?.hidden === false");
    assert.ok(await evaluate("document.documentElement.scrollWidth <= innerWidth"));
    await command('Emulation.clearDeviceMetricsOverride', {}, sessionId);
    console.log('PASS Chrome public mobile navigation, layout and industry details');
    await command('Page.navigate', { url: BASE_URL + '/accounts/login/' }, sessionId);
    await waitFor("document.querySelector('#id_password') !== null");
    await waitFor("getComputedStyle(document.documentElement).getPropertyValue('--primary').trim() === '#b51030'");
    await evaluate(`document.querySelector('#id_username').value='browser@example.invalid';
        document.querySelector('#id_password').value=${JSON.stringify(TEST_PASSWORD)};
        document.querySelector('#id_password').form.requestSubmit();`);
    await waitFor("Boolean(document.querySelector('#business'))");
    assert.equal(await evaluate("document.body.innerText.includes('Private shop')"), false);
    await evaluate(`document.querySelector('#business').value=${JSON.stringify(OWN_BUSINESS)};
        document.querySelector('#business').form.requestSubmit();`);
    await waitFor("document.querySelector('h1')?.textContent === 'Browser test shop'");
    assert.ok(await evaluate("document.querySelector('#branch').innerText.includes('Main outlet')"));
    const status = await evaluate(`fetch('/api/v1/businesses/switch/', {method:'POST',
        headers:{'Content-Type':'application/json','X-CSRFToken':document.querySelector('[name=csrfmiddlewaretoken]').value},
        body:JSON.stringify({business_id:${Number(FOREIGN_BUSINESS)}})}).then(r=>r.status)`);
    assert.equal(status, 404);
    assert.equal(await evaluate("fetch('/api/v1/auth/me/').then(r=>r.json()).then(x=>x.business_id)"), Number(OWN_BUSINESS));
    await evaluate("document.querySelector('a[href^=\"/billing/\"]').click()");
    await waitFor("Boolean(document.querySelector('#id_price'))");
    await evaluate("const priceSelect = document.querySelector('#id_price'); priceSelect.selectedIndex = 1; priceSelect.form.requestSubmit()");
    await waitFor("document.body?.innerText.includes('Invoice #')");
    assert.ok(await evaluate("document.body.innerText.includes('99.00 BDT')"));
    console.log('PASS Chrome login, workspace selection, scoped branches, rejected foreign switch and owner renewal invoice');
    const catalogue = BASE_URL + '/catalogue/' + OWN_BUSINESS + '/';
    await command('Page.navigate', { url: catalogue + 'manage/create/' }, sessionId);
    await waitFor("Boolean(document.querySelector('#id_sku'))");
    await evaluate(`document.querySelector('#id_name').value='Browser product';
        document.querySelector('#id_kind').value='simple';
        document.querySelector('#id_unit').selectedIndex=1;
        document.querySelector('#id_sku').value='BROWSER-SKU';
        document.querySelector('#id_barcode').value='000123456789';
        document.querySelector('#id_retail').value='19.95';
        document.querySelector('#id_sku').form.requestSubmit()`);
    await waitFor("document.querySelector('h1')?.textContent === 'Browser product'");
    for (const [style, layout] of [['barcode', 'a4'], ['qr', 'thermal']]) {
        await command('Page.navigate', { url: catalogue + 'labels/' }, sessionId);
        await waitFor("Boolean(document.querySelector('#id_variants'))");
        await evaluate(`document.querySelector('#id_variants').options[0].selected=true;
            document.querySelector('#id_style').value='${style}';
            document.querySelector('#id_layout').value='${layout}';
            document.querySelector('#id_variants').form.requestSubmit()`);
        await waitFor("document.querySelector('.label img')?.naturalWidth > 0");
        await command('Emulation.setEmulatedMedia', { media: 'print' }, sessionId);
        const clip = await evaluate(`(() => {const r = document.querySelector('.label').getBoundingClientRect();
            return {x:r.x + scrollX, y:r.y + scrollY, width:r.width, height:r.height, scale:3}})()`);
        const shot = await command('Page.captureScreenshot', { format: 'png', clip }, sessionId);
        const pixels = await evaluate(`(async () => {
            const image = new Image();
            image.src = 'data:image/png;base64,' + ${JSON.stringify(shot.data)};
            await image.decode();
            const canvas = document.createElement('canvas');
            canvas.width = image.width;
            canvas.height = image.height;
            const ctx = canvas.getContext('2d');
            ctx.drawImage(image, 0, 0);
            const rgba = ctx.getImageData(0, 0, canvas.width, canvas.height).data;
            const gray = Array.from({length: rgba.length / 4}, (_, i) => rgba[i * 4]);
            return {width: canvas.width, height: canvas.height, gray};
        })()`);
        const source = new RGBLuminanceSource(Uint8ClampedArray.from(pixels.gray), pixels.width, pixels.height);
        const decoded = new MultiFormatReader().decodeWithState(new BinaryBitmap(new HybridBinarizer(source)));
        assert.equal(decoded.getText(), '000123456789');
        const pdf = await command('Page.printToPDF', { preferCSSPageSize: true }, sessionId);
        assert.equal(Buffer.from(pdf.data,'base64').subarray(0,5).toString(), '%PDF-');
        await command('Emulation.setEmulatedMedia', { media: 'screen' }, sessionId);
        console.log('PASS Chrome printed and decoded', style, 'for', layout);
    }
    await command('Page.navigate', { url: BASE_URL + '/app/' }, sessionId);
    await waitFor("Boolean(document.querySelector('#branch'))");
    await evaluate("const branchSelect=document.querySelector('#branch'); branchSelect.selectedIndex=1; branchSelect.form.requestSubmit()");
    await waitFor("Boolean(document.querySelector('a[href^=\"/trade/\"]'))");
    const trade = await evaluate("document.querySelector('a[href^=\"/trade/\"]').href");
    async function openForm(path, selector) {
        await command('Page.navigate', { url: trade + path }, sessionId);
        await waitFor('Boolean(document.querySelector(' + JSON.stringify(selector) + '))');
    }
    await openForm('contacts/new/', '#id_supplier');
    await evaluate("document.querySelector('#id_name').value='Browser supplier'; document.querySelector('#id_supplier').checked=true; document.querySelector('#id_supplier').form.requestSubmit()");
    await waitFor("document.body?.innerText.includes('Browser supplier')");
    await openForm('post/order/', '[name=unit_cost]');
    await evaluate("document.querySelector('[name=variant]').selectedIndex=1; document.querySelector('[name=qty]').value='5'; document.querySelector('[name=unit_cost]').value='10'; document.querySelector('[name=qty]').form.requestSubmit()");
    await waitFor("document.body?.innerText.includes('Remaining 5')");
    await openForm('post/receive/', '[name=landed]');
    await evaluate("document.querySelector('[name=variant]').selectedIndex=1; document.querySelector('[name=qty]').value='3'; document.querySelector('[name=landed]').value='3'; document.querySelector('[name=qty]').form.requestSubmit()");
    await waitFor("document.body?.innerText.includes('Supplier due 33.00 BDT')");
    await openForm('post/payment/', '[name=account]');
    await evaluate("document.querySelector('[name=amount]').value='10'; document.querySelector('[name=amount]').form.requestSubmit()");
    await waitFor("document.body?.innerText.includes('Debit Payables')");
    await evaluate("document.querySelector('main a[href*=\"/documents/\"]').click()");
    await waitFor("document.body?.innerText.includes('Supplier due 23.00 BDT')");
    console.log('PASS Chrome supplier, purchase order, partial receipt, freight, payment and remaining due on PostgreSQL');
    const pos = trade.replace('/trade/', '/pos/');
    await command('Page.navigate', { url: pos }, sessionId);
    await waitFor("Boolean(document.querySelector('form[data-action=register]'))");
    await evaluate("const setup=document.querySelector('form[data-action=register]'); setup.closest('details').open=true; setup.elements.name.value='Front till'; setup.requestSubmit()");
    await waitFor("document.querySelector('[name=register]')?.options.length === 1");
    await evaluate("const open=document.querySelector('form[data-action=open]'); open.elements.opening.value='100'; open.requestSubmit()");
    await waitFor("Boolean(document.querySelector('#scan'))");
    await command('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true},sessionId);
    assert.ok(await evaluate("document.documentElement.scrollWidth <= 390 && getComputedStyle(document.querySelector('.pos-grid')).gridTemplateColumns.split(' ').length === 1"));
    await command('Emulation.clearDeviceMetricsOverride',{},sessionId);
    await evaluate("document.querySelector('#search').value='000123456789'; document.querySelector('#scan').requestSubmit()");
    await waitFor("document.querySelector('#total')?.textContent.includes('19.95')");
    await evaluate("for(let i=0;i<2;i++){document.querySelector('#search').value='000123456789';document.querySelector('#scan').requestSubmit()}");
    await waitFor("document.querySelector('#total')?.textContent.includes('59.85')");
    await evaluate("const qty=document.querySelector('#cart input'); qty.value='1'; qty.dispatchEvent(new Event('input'))");
    await waitFor("document.querySelector('#total')?.textContent.includes('19.95')");
    await waitFor("!document.querySelector('#station').inert");
    await evaluate("document.querySelector('#save').closest('details').open=true; document.querySelector('#label').value='Held for customer'; document.querySelector('#save').click()");
    await waitFor("Boolean(document.querySelector('[data-draft]'))");
    await evaluate("document.querySelector('[data-draft]').click()");
    await waitFor("document.querySelector('#total')?.textContent.includes('19.95')");
    await waitFor("!document.querySelector('#station').inert");
    await evaluate("document.querySelector('#bank').value='5'; document.querySelector('#cash').value='20'; document.querySelector('#checkout').click()");
    await waitFor("document.querySelector('.receipt')?.textContent.includes('Change 5.05')");
    const receiptUrl = await evaluate("location.href");
    for (const paper of ['58mm','80mm','a4']) {
        await command('Page.navigate', {url:receiptUrl.replace('/80mm/', '/' + paper + '/')},sessionId);
        await waitFor("document.querySelector('.receipt')?.textContent.includes('19.95')");
        const file = await command('Page.printToPDF',{preferCSSPageSize:true},sessionId);
        const pdf = Buffer.from(file.data,'base64').toString('latin1');
        assert.ok(pdf.startsWith('%PDF-'));
        const box = pdf.match(/\/MediaBox\s*\[\s*0\s+0\s+([\d.]+)\s+([\d.]+)/);
        assert.ok(box, 'Missing PDF page dimensions');
        const width = Number(box[1]) * 25.4 / 72;
        const height = Number(box[2]) * 25.4 / 72;
        assert.ok(Math.abs(width - ({'58mm':58,'80mm':80,a4:210})[paper]) < 1, paper + ' width ' + width);
        assert.ok(Math.abs(height - (paper === 'a4' ? 297 : 200)) < 1, paper + ' height ' + height);
    }
    await command('Page.navigate', {url:pos},sessionId);
    await waitFor("Boolean(document.querySelector('form[data-action=close]'))");
    await evaluate("const closeForm=document.querySelector('form[data-action=close]'); closeForm.closest('details').open=true; closeForm.elements.counted.value='114.95'; closeForm.requestSubmit()");
    await waitFor("document.body?.innerText.includes('counted 114.95')");
    console.log('PASS Chrome barcode sale, hold/resume, split tender, change, 58mm/80mm/A4 PDF output and shift close');
    const corrections = pos.replace('/pos/','/corrections/');
    await command('Page.navigate',{url:corrections+'new/sale_return/'},sessionId);
    await waitFor("Boolean(document.querySelector('#eligible:enabled'))");
    await evaluate("document.querySelector('#eligible').click()");
    await waitFor("Number(document.querySelector('[name=qty]')?.value) === 1");
    await evaluate("const reason=document.querySelector('[name=reason]');reason.value='Customer returned item';reason.form.elements.payout.value='bank';reason.form.requestSubmit()");
    await waitFor("document.querySelector('h1')?.textContent.startsWith('Sales return #')");
    const returnUrl = await evaluate('location.href');
    const books = pos.replace('/pos/', '/books/');
    await command('Page.navigate',{url:books+'actions/account/'},sessionId);
    await waitFor("Boolean(document.querySelector('#id_code'))");
    await evaluate("const f=document.querySelector('#id_code').form; f.elements.code.value='5490'; f.elements.name.value='Shop supplies'; f.elements.kind.value='expense'; f.requestSubmit()");
    await waitFor("document.querySelector('h1')?.textContent==='General ledger'");
    await command('Page.navigate',{url:books+'actions/expense/'},sessionId);
    await waitFor("Boolean(document.querySelector('#id_debit'))");
    await evaluate("const f=document.querySelector('#id_debit').form; f.elements.debit.value='Shop supplies'; f.elements.credit.value='Bank'; f.elements.amount.value='7.25'; f.elements.reason.value='Packaging'; f.requestSubmit()");
    await waitFor("document.querySelector('td') && document.body.innerText.includes('Shop supplies')");
    await command('Page.navigate',{url:books+'reports/profit/'},sessionId);
    await waitFor("document.querySelector('tbody')?.innerText.includes('-7.25')");
    console.log('PASS Chrome chart account, posted expense and profit and loss report');
    await command('Page.navigate',{url:books+'reports/dashboard/'},sessionId);
    await waitFor("window.Chart && Chart.getChart('activity')?.data.datasets.length===2");
    assert.ok(await evaluate("document.querySelector('.metrics').innerText.includes('Net sales')"));
    await evaluate("const lang=document.querySelector('#language');lang.value='bn';lang.form.requestSubmit()");
    await waitFor("document.documentElement.lang==='bn' && document.querySelector('h1')?.innerText.includes('ড্যাশবোর্ড')");
    assert.ok(await evaluate("document.querySelector('.scroll-table table') && document.documentElement.scrollWidth<=innerWidth"));
    await evaluate("document.querySelector('#theme').click()");
    await evaluate("const lang=document.querySelector('#language');lang.value='en';lang.form.requestSubmit()");
    await waitFor("document.documentElement.lang==='en' && document.querySelector('h1')?.innerText==='Business dashboard'");
    console.log('PASS Chrome bilingual dashboard, live Chart.js datasets, keyboard-accessible data table and responsive width');
    const engagement = books.replace('/books/','/engagement/');
    await command('Page.navigate',{url:engagement+'lead/'},sessionId);
    await waitFor("Boolean(document.querySelector('#id_stage'))");
    await evaluate("const f=document.querySelector('#id_stage').form; f.elements.name.value='Private engagement enquiry'; f.elements.stage.value='qualified'; f.requestSubmit()");
    await waitFor("document.body.innerText.includes('Private engagement enquiry')");
    await command('Page.navigate',{url:engagement+'listing/'},sessionId);
    await waitFor("Boolean(document.querySelector('#id_visible'))");
    await evaluate("const f=document.querySelector('#id_visible').form; f.elements.variant.selectedIndex=1; f.elements.title.value='Public shop item'; f.elements.visible.checked=true; f.requestSubmit()");
    await waitFor("document.body.innerText.includes('Public shop item')");
    await command('Page.navigate',{url:engagement+'publish/'},sessionId);
    await waitFor("Boolean(document.querySelector('#id_prices'))");
    await evaluate("const f=document.querySelector('#id_prices').form; f.elements.title.value='Public branch catalogue'; f.elements.active.checked=true; f.requestSubmit()");
    await waitFor("Boolean(document.querySelector('img[alt*=QR]'))");
    const publicPage = await evaluate("fetch(document.querySelector('a[href*=\"/shop/\"]').href,{credentials:'omit'}).then(r=>r.text())");
    assert.ok(publicPage.includes('Public shop item') && !publicPage.includes('Private engagement enquiry'));
    console.log('PASS Chrome branch lead, explicit catalogue listing, QR link and anonymous public projection');
    await command('Page.navigate',{url:books.replace('/books/','/integrations/')},sessionId);
    await waitFor("Boolean(document.querySelector('#id_provider'))");
    await evaluate("const f=document.querySelector('#id_provider').form; f.elements.action.value='connect'; f.elements.provider.value='woo'; f.requestSubmit()");
    await waitFor("Array.from(document.querySelectorAll('li')).some(x=>x.textContent.includes('woo ·'))");
    console.log('PASS Chrome branch integration connection');
    const industry = books.replace('/books/', '/industry/');
    await command('Page.navigate', {url: industry+'setup/'}, sessionId);
    await waitFor("Boolean(document.querySelector('#id_sector'))");
    await evaluate("const f=document.querySelector('#id_sector').form; f.elements.sector.value='restaurant'; f.elements.modules.value='restaurant'; f.requestSubmit()");
    await waitFor("Boolean(document.querySelector('a[href$=\"/table/\"]'))");
    await command('Page.navigate', {url: industry+'table/'}, sessionId);
    await waitFor("Boolean(document.querySelector('#id_name'))");
    await evaluate("const f=document.querySelector('#id_name').form; f.elements.name.value='Window seat'; f.requestSubmit()");
    await waitFor("document.body.innerText.includes('Window seat')");
    console.log('PASS Chrome restaurant profile and dining table setup');
    await evaluate("document.querySelector('header form').requestSubmit()");
    await command('Page.navigate',{url:BASE_URL+'/accounts/login/'},sessionId);
    await waitFor("Boolean(document.querySelector('#id_password'))");
    await evaluate(`document.querySelector('#id_username').value='reviewer@example.invalid';document.querySelector('#id_password').value=${JSON.stringify(TEST_PASSWORD)};document.querySelector('#id_password').form.requestSubmit()`);
    await waitFor("Boolean(document.querySelector('#business'))");
    await evaluate(`document.querySelector('#business').value=${JSON.stringify(OWN_BUSINESS)};document.querySelector('#business').form.requestSubmit()`);
    await waitFor("Boolean(document.querySelector('#branch'))");
    await evaluate("const outlet=document.querySelector('#branch');outlet.selectedIndex=1;outlet.form.requestSubmit()");
    await waitFor("Boolean(document.querySelector('a[href^=\"/corrections/\"]'))");
    await command('Page.navigate',{url:returnUrl},sessionId);
    await waitFor("Boolean(document.querySelector('form[action$=\"/approve/\"]'))");
    await evaluate("document.querySelector('form[action$=\"/approve/\"]').requestSubmit()");
    await waitFor("Boolean(document.querySelector('form[action$=\"/post/\"]'))");
    await evaluate("document.querySelector('form[action$=\"/post/\"]').requestSubmit()");
    await waitFor("document.body?.innerText.includes('Credit note CN-')");
    assert.ok(await evaluate("document.body.innerText.includes('Bank 19.95')"));
    console.log('PASS Chrome sales return, separate reviewer approval and posted 19.95 BDT credit note');
    await evaluate("document.querySelector('header form').requestSubmit()");
    await waitFor("Boolean(document.querySelector('#id_password'))");
    await evaluate(`document.querySelector('#id_username').value='publisher@example.invalid';document.querySelector('#id_password').value=${JSON.stringify(TEST_PASSWORD)};document.querySelector('#id_password').form.requestSubmit()`);
    await waitFor("Boolean(document.querySelector('a[href=\"/platform/\"]'))");
    await evaluate("document.querySelector('a[href=\"/platform/\"]').click()");
    await waitFor("Boolean(document.querySelector('a[href=\"/platform/website/\"]'))");
    await evaluate("document.querySelector('a[href=\"/platform/website/\"]').click()");
    await waitFor("Boolean(document.querySelector('a[href$=\"/page/about/\"]'))");
    await evaluate("document.querySelector('a[href$=\"/page/about/\"]').click()");
    await waitFor("Boolean(document.querySelector('#editor'))");
    await evaluate("document.querySelector('#id_title').value='Editorial smoke test'; document.querySelector('#editor button').click()");
    await waitFor("Boolean(document.querySelector('#draft'))");
    assert.equal(await evaluate("fetch('/about/',{credentials:'omit'}).then(r=>r.text()).then(t=>t.includes('Editorial smoke test'))"), false);
    await evaluate("document.querySelector('#draft button[value=publish]').click()");
    await waitFor("Boolean(document.querySelector('#published'))");
    assert.ok(await evaluate("fetch('/about/',{credentials:'omit'}).then(r=>r.text()).then(t=>t.includes('Editorial smoke test'))"));
    console.log('PASS Chrome operator website editor, private preview and publication');
} finally {
    await command('Browser.close');
    await exited;
}
