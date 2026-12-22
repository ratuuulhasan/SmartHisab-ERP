const returnBangla = document.documentElement.lang === "bn";
for (const section of document.querySelectorAll("[data-lines]")) {
    const add = section.querySelector("[data-add]");
    add.addEventListener("click", () => {
        if (section.querySelectorAll("fieldset").length >= 100) return;
        const line = section.querySelector("fieldset").cloneNode(true);
        for (const field of line.querySelectorAll("input")) field.value = "";
        const remove = document.createElement("button");
        remove.type = "button";
        remove.textContent = returnBangla ? "এই সারি সরান" : "Remove line";
        remove.onclick = () => line.remove();
        line.append(remove);
        section.insertBefore(line, add);
    });
}

const fill = document.getElementById("eligible");
if (fill) fill.disabled = false;
fill?.addEventListener("click", async () => {
    const form = fill.form, status = document.getElementById("eligible-status");
    const source = form.elements.source.value;
    if (!source) return;
    fill.disabled = true;
    try {
        const response = await fetch(fill.dataset.url.replace(/0\/$/, source + "/"));
        if (!response.ok) throw new Error("Could not load original lines.");
        const result = await response.json();
        if (form.elements.source.value !== source) return;
        const section = form.querySelector("[data-lines]");
        section.querySelectorAll("fieldset:not(:first-child)").forEach(row => row.remove());
        form.elements.warehouse.value = result.warehouse;
        section.querySelector("[name=qty]").value = "";
        result.lines.forEach((item, index) => {
            if (index) section.querySelector("[data-add]").click();
            const row = section.querySelectorAll("fieldset")[index];
            row.querySelector("[name=variant]").value = item.variant;
            row.querySelector("[name=qty]").value = item.qty;
        });
        status.textContent = result.lines.length
            ? (returnBangla ? "পরিমাণ এসেছে। আংশিক ফেরতের জন্য পরিমাণ কমান।" : "Quantities loaded. Reduce them for a partial return.")
            : (returnBangla ? "সব পণ্য আগেই ফেরত এসেছে।" : "Fully returned.");
    } catch {
        status.textContent = returnBangla ? "মূল চালান আনা যায়নি। আবার চেষ্টা করুন।" : "Could not load original lines. Try again.";
    } finally {
        fill.disabled = false;
    }
});
