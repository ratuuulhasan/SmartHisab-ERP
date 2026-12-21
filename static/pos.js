const labels = JSON.parse(document.getElementById("pos-labels").textContent);
const tr = key => Object.prototype.hasOwnProperty.call(labels, key) ? labels[key] : key;
const station = document.querySelector("#station");
const el = id => document.getElementById(id);
const base = station.dataset.api.replace(/items\/$/, "");
const csrf = station.querySelector("[name=csrfmiddlewaretoken]").value;
const pendingKey = "smarthisab:payment:" + station.dataset.cashier + ":" + base;
let cart = [], saved = null, quote = null, previewVersion = 0, searchVersion = 0, working = false;
let queuedScans = 0, scanQueue = Promise.resolve();
const show = text => { el("status").textContent = text; };
async function request(path, data) {
    const response = await fetch(base + path, data === undefined ? {} : {
        method:"POST", headers:{"Content-Type":"application/json","X-CSRFToken":csrf}, body:JSON.stringify(data)
    });
    const reply = await response.json();
    if (!response.ok) {
        const error = new Error(reply.fields && Object.keys(reply.fields).length ? JSON.stringify(reply.fields, (_, v) => typeof v === "string" ? tr(v) : v) : tr(reply.detail) || tr("Request failed"));
        error.definitive = response.status >= 400 && response.status < 500;
        throw error;
    }
    return reply;
}
function action(fn) {
    return async event => {
        event.preventDefault();
        if (working) return;
        if (queuedScans) { show(tr("Finishing barcode lookup…")); return; }
        working = true;
        station.inert = true;
        try { show(""); await fn(event); }
        catch (error) { show(error.message); }
        finally { station.inert = false; working = false; }
    };
}
function body() {
    return {lines:cart.map(({variant,qty,discount}) => ({variant,qty,discount})),
            ...(el("tracking")?.value.trim() ? {tracking:el("tracking").value.trim()} : {}),
            ...(el("promotion")?.value.trim() ? {promotion:el("promotion").value.trim()} : {}),
            discount:el("discount")?.value || "0", customer:el("customer").value || null, notes:el("notes").value};
}
function settlement() {
    if (!quote) { el("settlement").textContent = ""; return; }
    const cents = value => Math.round(Number(value || 0) * 100);
    const residual = cents(quote.total) - cents(el("cash").value) - cents(el("bank").value) - cents(el("credit").value);
    el("settlement").textContent = residual < 0 ? tr("Change") + " · " + (-residual / 100).toFixed(2) : tr("Due") + " · " + (residual / 100).toFixed(2);
}
async function preview() {
    const version = ++previewVersion;
    quote = null;
    for (const price of el("cart").querySelectorAll("output")) price.textContent = "";
    settlement();
    el("total").textContent = cart.length ? tr("Calculating…") : tr("Total") + " · 0.00 BDT";
    if (!cart.length) return;
    try {
        const result = await request("preview/",body());
        if (version !== previewVersion) return;
        quote = result;
        for (const line of quote.lines) {
            const price = el("cart").querySelector('output[data-variant="'+line.variant+'"]');
            if (price) price.textContent = tr("Unit price") + " · " + line.price + " BDT";
        }
        el("total").textContent = tr("Total") + " · " + quote.total + " BDT · " + tr("Tax") + " " + quote.tax;
        settlement();
    } catch (error) { if (version === previewVersion) show(error.message); }
}
function button(label, handler) {
    const b = document.createElement("button");
    b.type = "button"; b.textContent = label; b.addEventListener("click",handler); return b;
}
function renderCart() {
    el("cart").replaceChildren();
    for (const item of cart) {
        const row = document.createElement("div");
        row.className = "pos-item";
        const name = document.createElement("strong");
        name.textContent = item.name + " · " + item.sku;
        row.append(name,button(tr("Remove"),() => { cart = cart.filter(x => x !== item); renderCart(); }));
        function field(label, prop, step, min) {
            const wrapper = document.createElement("label"), input = document.createElement("input");
            wrapper.textContent = label; input.type = "number"; input.step = step; input.min = min;
            input.value = item[prop]; input.oninput = () => { item[prop] = input.value; preview(); };
            wrapper.append(input); row.append(wrapper);
        }
        field(tr("Quantity"),"qty",".000001",".000001");
        if (station.dataset.discounts === "1") field(tr("Line discount (BDT)"),"discount",".01","0");
        const price = document.createElement("output");
        price.dataset.variant = item.variant;
        row.append(price);
        el("cart").append(row);
    }
    preview();
}
function add(item) {
    const existing = cart.find(row => row.variant === item.variant);
    if (existing) existing.qty = (Math.round(Number(existing.qty)*1000000)+1000000)/1000000 + "";
    else cart.push({...item,qty:"1",discount:"0"});
    renderCart(); el("search").focus();
}
async function search() {
    const version = ++searchVersion;
    try {
        const rows = await request("items/?customer="+encodeURIComponent(el("customer").value)+"&q="+encodeURIComponent(el("search").value));
        if (version !== searchVersion) return;
        const grid = el("products");
        grid.replaceChildren(...rows.map(item => {
            const tile = button(item.name, () => add(item));
            const details = document.createElement("small");
            details.textContent = item.sku + " " + item.options;
            const price = document.createElement("strong");
            price.textContent = "৳ " + item.price;
            tile.append(details, price);
            return tile;
        }));
        if (!rows.length) grid.textContent = grid.dataset.empty;
    } catch (error) { show(error.message); }
}
async function deliver(record) {
    sessionStorage.setItem(pendingKey,JSON.stringify(record));
    el("retry").hidden = false;
    try {
        const result = await request(record.path,record.data);
        sessionStorage.removeItem(pendingKey); location.assign(result.url);
    } catch (error) {
        if (error.definitive) {
            sessionStorage.removeItem(pendingKey);
            el("retry").hidden = true;
            if (record.path === "checkout/") await preview();
        }
        throw error;
    }
}
async function payment(path,data) {
    if (sessionStorage.getItem(pendingKey)) throw new Error(tr("Recover the pending payment before posting another."));
    return deliver({path,data:{...data,key:crypto.randomUUID(),shift:station.dataset.shift}});
}
el("retry").hidden = !sessionStorage.getItem(pendingKey);
el("retry").addEventListener("click",action(() => deliver(JSON.parse(sessionStorage.getItem(pendingKey)))));
el("fullscreen").addEventListener("click",action(() => document.fullscreenElement ? document.exitFullscreen() : station.requestFullscreen()));
for (const form of station.querySelectorAll("[data-action]")) {
    form.addEventListener("submit",action(async () => {
        const data = Object.fromEntries(new FormData(form));
        if (form.dataset.action === "collect") return payment("collect/",data);
        await request(form.dataset.action+"/",data); location.reload();
    }));
}
if (el("scan")) {
    el("search").addEventListener("input",search);
    el("customer").addEventListener("change",search);
    el("scan").addEventListener("submit",event => {
        event.preventDefault();
        const code = el("search").value.trim();
        if (!code || working) return;
        el("search").value = "";
        queuedScans++;
        scanQueue = scanQueue.then(async () => {
            const rows = await request("items/?customer="+encodeURIComponent(el("customer").value)+"&barcode="+encodeURIComponent(code));
            if (!rows.length) throw new Error(tr("Unknown barcode") + ": " + code);
            add(rows[0]);
        }).catch(error => show(error.message)).finally(() => {
            queuedScans--;
            if (!queuedScans && !el("search").value) search();
        });
    });
    for (const id of ["discount","customer","promotion"]) el(id)?.addEventListener("input",preview);
    for (const id of ["cash","bank","credit"]) el(id).addEventListener("input",settlement);
    el("exact").onclick = () => { if (quote) {el("credit").value="0"; el("bank").value="0"; el("cash").value=quote.total; settlement();} };
    el("checkout").addEventListener("click",action(async () => {
        if (!quote) throw new Error(tr("Review cart quantities and the calculated total."));
        await payment("checkout/",{...body(),...saved,expected:quote.total,cash:el("cash").value || "0",bank:el("bank").value || "0",credit:el("credit").value || "0"});
    }));
    el("save").addEventListener("click",action(async () => {
        await request("save/",{cart:body(),...saved,label:el("label").value,kind:el("kind").value}); location.reload();
    }));
    for (const b of station.querySelectorAll("[data-draft]")) b.addEventListener("click",action(async () => {
        if (cart.length && !confirm(tr("Replace the current cart with this saved sale?"))) return;
        const d = await request("draft/"+b.dataset.draft+"/");
        saved = {draft:d.id,revision:d.revision};
        cart = d.cart.lines.map(item => ({...d.lines.find(x=>x.variant===item.variant),...item}));
        el("customer").value = d.cart.customer || ""; search(); el("notes").value = d.cart.notes;
        if (el("tracking")) el("tracking").value = d.cart.tracking || "";
        if (el("discount")) el("discount").value = d.cart.discount;
        if (el("promotion")) el("promotion").value = d.cart.promotion || "";
        el("label").value = d.label; el("kind").value = d.kind;
        renderCart();
    }));
    document.addEventListener("keydown",event => {
        if (event.key === "F2") {event.preventDefault(); el("search").focus();}
    });
    search();
}
