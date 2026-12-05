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
    await command('Page.navigate', { url: BASE_URL + '/' }, sessionId);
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
} finally {
    await command('Browser.close');
    await exited;
}
