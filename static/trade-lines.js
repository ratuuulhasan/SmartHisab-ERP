const lines = document.getElementById("trade-lines");
for (const button of lines.querySelectorAll("[data-remove]")) {
    button.addEventListener("click", () => button.closest("fieldset").remove());
}
document.getElementById("add-line").addEventListener("click", () => {
    if (lines.children.length >= 100) return;
    const row = lines.firstElementChild.cloneNode(true);
    row.querySelectorAll("[data-remove]").forEach(node => node.remove());
    for (const input of row.querySelectorAll("select,input")) input.value = "";
    const remove = document.createElement("button");
    remove.type = "button";
    remove.textContent = lines.dataset.remove;
    remove.addEventListener("click", () => row.remove());
    row.append(remove);
    lines.append(row);
    row.querySelector("select").focus();
});
