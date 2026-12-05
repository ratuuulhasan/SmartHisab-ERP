const lines = document.getElementById("trade-lines");
document.getElementById("add-line").addEventListener("click", () => {
    if (lines.children.length >= 100) return;
    const row = lines.firstElementChild.cloneNode(true);
    for (const input of row.querySelectorAll("select,input")) input.value = "";
    const remove = document.createElement("button");
    remove.type = "button";
    remove.textContent = "Remove line";
    remove.addEventListener("click", () => row.remove());
    row.append(remove);
    lines.append(row);
    row.querySelector("select").focus();
});
