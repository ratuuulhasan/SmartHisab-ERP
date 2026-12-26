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
function validationMessage(message, status) {
    if (status >= 500) return tr("Check the transaction status before retrying.");
    if (Object.prototype.hasOwnProperty.call(labels, message)) return labels[message];
    if (status === 401 || status === 403) return tr("Check your access or sign in again.");
    if (document.documentElement.lang === "bn") {
        const match = /^Identify exactly ([0-9.]+) units of (.+)\.$/.exec(message);
        if (match) return match[2] + " পণ্যের ব্যাচ বা সিরিয়ালে মোট " + match[1] + " দিন।";
        if (!/[\u0980-\u09ff]/.test(message)) return tr("Check the items and try again.");
    }
    return message;
}
async function request(path, data) {
    const response = await fetch(base + path, data === undefined ? {} : {
        method:"POST", headers:{"Content-Type":"application/json","X-CSRFToken":csrf}, body:JSON.stringify(data)
    }).catch(() => { throw new Error(tr("Check the connection and retry.")); });
    const reply = await response.json().catch(() => { throw new Error(tr("Check the connection and retry.")); });
    if (!response.ok) {
        const firstMessage = value => typeof value === "string" ? value :
            Object.values(value || {}).map(firstMessage).find(Boolean);
        const error = new Error(validationMessage(firstMessage(reply.fields) || reply.detail || "Check the items and try again.", response.status));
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
function walletFields(prefix) {
    const group = el(prefix+"-wallet");
    if (!group) return {};
    const fields = Object.fromEntries(Array.from(group.querySelectorAll("[name]"), input => [input.name,input.value.trim()]));
    if (!fields.wallet && !fields.wallet_reference && !Number(fields.wallet_amount) && !Number(fields.wallet_fee)) return {};
    if (!fields.wallet || !group.querySelector("[name=wallet_amount]").validity.valid ||
        !(Number(fields.wallet_amount)>0) || fields.wallet_fee === "" || !group.querySelector("[name=wallet_fee]").validity.valid || Number(fields.wallet_fee) >= Number(fields.wallet_amount) || !/^[A-Za-z0-9_-]{4,64}$/.test(fields.wallet_reference)) {
        throw new Error(tr("Check the wallet, amount and transaction ID."));
    }
    return fields;
}
function settlement() {
    for (const id of ["exact", "all-bank", "all-card", "checkout"]) if (el(id)) el(id).disabled = !quote;
    const note = el("settlement");
    const choose = el("choose-customer");
    const pay = el("checkout");
    choose.hidden = true;
    pay.textContent = tr("Complete sale");
    note.classList.remove("attention");
    if (!quote) { note.textContent = ""; return; }
    if (["cash","credit","bank","card"].some(id => el(id) && !el(id).validity.valid)) {
        note.textContent = tr("Check the highlighted amounts.");
        note.classList.add("attention");
        el("checkout").disabled = true;
        return;
    }
    const cents = value => Math.round(Number(value || 0) * 100);
    const credit = cents(el("credit").value);
    let wallet;
    try {
        wallet = walletFields("sale");
        if (wallet.wallet && Number(el("card")?.value)) throw new Error(tr("Record card and wallet payments separately."));
    }
    catch (error) {
        note.textContent = error.message;
        note.classList.add("attention");
        pay.disabled = true;
        return;
    }
    if (wallet.wallet) pay.textContent = tr("Send for owner approval");
    const nonCash = cents(el("bank").value) + cents(el("card")?.value) + credit + cents(wallet.wallet_amount);
    const residual = cents(quote.total) - cents(el("cash").value) - nonCash;
    const customer = el("customer").value;
    if (nonCash > cents(quote.total) || (credit && !customer)) {
        note.textContent = nonCash > cents(quote.total)
            ? tr("Non-cash payments cannot exceed the total.")
            : tr("Choose a customer to use store credit.");
        note.classList.add("attention");
        choose.hidden = nonCash > cents(quote.total);
        pay.disabled = true;
        return;
    }
    note.classList.toggle("attention", residual > 0);
    note.textContent = residual === 0 ? tr("Payment matches total") :
        (residual < 0 ? tr("Change") : tr("Due")) + " · ৳ " + (Math.abs(residual) / 100).toFixed(2);
    if (residual <= 0) return;
    if (station.dataset.canCredit !== "1") {
        note.textContent += " · " + tr("Only full payment is allowed for your role.");
        pay.disabled = true;
    } else if (!customer) {
        note.textContent += " · " + tr("Select a customer for a due sale.");
        choose.hidden = false;
        pay.disabled = true;
    } else {
        pay.textContent = (wallet.wallet ? tr("Send for owner approval") : tr("Record sale with due")) + " · ৳ " + (residual / 100).toFixed(2);
    }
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
    el("cart-count").textContent = tr("Product lines") + " · " + cart.length;
    el("jump-count").textContent = cart.length;
    for (const item of cart) {
        const row = document.createElement("div");
        row.className = "pos-item";
        const name = document.createElement("strong");
        name.textContent = [item.name, item.options, item.sku].filter(Boolean).join(" · ");
        row.append(name,button(tr("Remove"),() => { cart = cart.filter(x => x !== item); renderCart(); }));
        function field(label, prop, step, min) {
            const wrapper = document.createElement("label"), input = document.createElement("input");
            wrapper.textContent = label; input.type = "number"; input.step = step; input.min = min;
            input.value = item[prop]; input.oninput = () => { item[prop] = input.value; preview(); };
            input.inputMode = "decimal";
            input.setAttribute("aria-label", label + " · " + name.textContent);
            if (prop === "qty") {
                const group = document.createElement("div");
                group.className = "pos-step";
                const stepper = delta => {
                    const control = button(delta > 0 ? "+" : "−", () => {
                        const next = Math.round(input.valueAsNumber * 1e6) + delta * 1e6;
                        if (!Number.isSafeInteger(next) || next <= 0) return;
                        input.value = String(next / 1e6);
                        input.dispatchEvent(new Event("input"));
                    });
                    control.setAttribute("aria-label", tr(delta > 0 ? "Increase quantity" : "Decrease quantity") + " · " + name.textContent);
                    return control;
                };
                const less = stepper(-1);
                input.addEventListener("input", () => less.disabled = !(input.valueAsNumber > 1));
                less.disabled = !(input.valueAsNumber > 1);
                group.append(less, input, stepper(1));
                row.append(wrapper, group);
                wrapper.htmlFor = input.id = "quantity-" + item.variant;
                wrapper.className = "pos-quantity";
            } else {
                wrapper.append(input); row.append(wrapper);
            }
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
function add(item, focusSearch = true) {
    const existing = cart.find(row => row.variant === item.variant);
    if (existing) existing.qty = (Math.round(Number(existing.qty)*1000000)+1000000)/1000000 + "";
    else cart.push({...item,qty:"1",discount:"0"});
    renderCart();
    if (focusSearch) el("search").focus();
}
function filterOptions(rows, picker, grid) {
    // Filter only this authorized page. Never infer a SKU from an option label.
    const axes = new Map();
    for (const row of rows) for (const [name, value] of row.choices) {
        if (!axes.has(name)) axes.set(name, new Set());
        axes.get(name).add(value);
    }
    const controls = new Map();
    el("variant-picker").hidden = !axes.size || rows.length < 2;
    if (rows.length < 2) axes.clear();
    for (const [name, values] of axes) {
        const select = controls.size ? document.createElement("select") : picker;
        if (select === picker) el("axis-name").textContent = tr(name);
        else {
            const label = document.createElement("label");
            label.textContent = tr(name);
            select.setAttribute("aria-controls", "products");
            label.append(select);
            el("more-options").append(label);
        }
        select.replaceChildren(new Option(tr("All"), ""));
        for (const value of [...values].sort((a,b) => a.localeCompare(b, undefined, {numeric:true}))) {
            select.add(new Option(value, value));
        }
        controls.set(name, select);
        select.onchange = apply;
    }
    function apply() {
        let visible = 0;
        const matches = (row, name, value) => !value || row.choices.some(([axis, item]) => axis === name && item === value);
        rows.forEach((row, index) => {
            const match = [...controls].every(([name, select]) => matches(row, name, select.value));
            grid.children[index].hidden = !match;
            if (match) visible++;
        });
        el("found").textContent = !visible && rows.length ? tr("No matching combination. Choose All or change an option.") : visible ? tr("Showing") + " · " + visible +
            (rows.length === 40 ? " · " + tr("Search to narrow the list.") : "") : grid.dataset.empty;
        grid.scrollTop = 0;
    }
    apply();
}

async function search() {
    const version = ++searchVersion;
    const picker = el("variant-choice");
    el("variant-picker").hidden = true;
    picker.replaceChildren(new Option(tr("All options"), ""));
    picker.onchange = null;
    el("more-options").replaceChildren();
    el("reset-search").hidden = !el("search").value;
    el("products").setAttribute("aria-busy", "true");
    el("products").replaceChildren();
    el("found").textContent = "";
    try {
        const rows = await request("items/?customer="+encodeURIComponent(el("customer").value)+"&q="+encodeURIComponent(el("search").value));
        if (version !== searchVersion) return;
        const grid = el("products");
        grid.replaceChildren(...rows.map(item => {
            // Touch selection should not summon the search keyboard over the cart.
            const tile = button(item.name, event => add(item, event.pointerType !== "touch" &&
                event.pointerType !== "pen" && !event.sourceCapabilities?.firesTouchEvents));
            tile.setAttribute("aria-label", [tr("Add to cart"), item.name, item.options, item.sku, item.price + " BDT"].filter(Boolean).join(" · "));
            if (item.thumbnail) {
                const photo = document.createElement("img");
                photo.alt = "";
                photo.loading = "lazy";
                photo.decoding = "async";
                photo.className = "pos-photo";
                photo.addEventListener("error", () => photo.remove());
                photo.src = item.thumbnail;
                tile.prepend(photo);
            }
            const details = document.createElement("small");
            details.textContent = item.sku;
            if (item.options) {
                const badge = document.createElement("span");
                badge.className = "pos-option";
                badge.textContent = item.options;
                tile.append(badge);
            }
            const price = document.createElement("strong");
            price.textContent = "৳ " + item.price;
            tile.append(details);
            if (item.on_hand !== undefined) {
                const stock = document.createElement("small");
                stock.className = "pos-stock";
                if (item.on_hand === "0") stock.classList.add("zero");
                stock.textContent = item.on_hand === "0" ? tr("Out of stock") : tr("Register stock") + " · " + item.on_hand;
                tile.setAttribute("aria-label", tile.getAttribute("aria-label") + " · " + stock.textContent);
                tile.append(stock);
            }
            tile.append(price);
            return tile;
        }));
        filterOptions(rows, picker, grid);
    } catch {
        if (version === searchVersion) el("found").textContent = tr("Could not load products. Try searching again.");
    } finally {
        if (version === searchVersion) el("products").removeAttribute("aria-busy");
    }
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
        if (form.dataset.action === "close" && !confirm(tr("Close this shift? Count the cash first."))) return;
        const data = Object.fromEntries(new FormData(form));
        if (form.dataset.action === "collect") {
            for (const key of ["wallet","wallet_amount","wallet_reference","wallet_fee"]) delete data[key];
            const wallet = walletFields("collect");
            if (!Number(data.card)) delete data.card;
            if (wallet.wallet && data.card) throw new Error(tr("Record card and wallet payments separately."));
            return payment("collect/",{...data,...wallet});
        }
        await request(form.dataset.action+"/",data); location.reload();
    }));
}
document.querySelector(".bar .locale")?.addEventListener("submit", event => {
    if (!cart.length && !working && !queuedScans) return;
    event.preventDefault();
    show(working || queuedScans ? tr("Wait for the current action to finish.") :
        tr("Save the cart or finish the sale before switching language."));
    el("status").scrollIntoView({block:"center"});
});
if (el("scan")) {
    renderCart();
    el("reset-search").onclick = () => { el("search").value = ""; search(); el("search").focus(); };
    el("search").addEventListener("input",search);
    el("choose-customer").onclick = () => el("customer").focus();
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
    for (const id of ["cash","bank","credit","card"]) el(id)?.addEventListener("input",settlement);
    el("sale-wallet")?.addEventListener("input",settlement);
    function fillAmount(method) {
        if (!quote) return;
        for (const input of document.querySelectorAll("#sale-wallet [name]")) input.value = input.name === "wallet_fee" ? "0" : "";
        for (const id of ["cash","bank","credit","card"]) if (el(id)) el(id).value = id === method ? quote.total : "0";
        settlement();
    }
    el("exact").onclick = () => fillAmount("cash");
    el("all-card")?.addEventListener("click", () => fillAmount("card"));
    el("all-bank").onclick = () => fillAmount("bank");
    el("checkout").addEventListener("click",action(async () => {
        if (!quote) throw new Error(tr("Review cart quantities and the calculated total."));
        await payment("checkout/",{...body(),...saved,...walletFields("sale"),...(Number(el("card")?.value) ? {card:el("card").value} : {}),expected:quote.total,cash:el("cash").value || "0",bank:el("bank").value || "0",credit:el("credit").value || "0"});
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
        if (working || event.altKey || event.ctrlKey || event.metaKey || document.querySelector("dialog[open]")) return;
        if (event.key === "F4") {event.preventDefault(); el("cash").focus(); el("cash").select();}
        if (event.key === "F2") {event.preventDefault(); el("search").focus();}
    });
    search();
}
