const menu = document.getElementById("menu");
const links = document.getElementById("links");
const compact = window.matchMedia("(max-width: 960px)");

function setOpen(open) {
    links.hidden = !open;
    menu.setAttribute("aria-expanded", String(open));
}

function syncMenu() {
    // Keep keyboard focus in the navigation when rotation hides the focused control.
    const restoreMenu = compact.matches && links.contains(document.activeElement);
    const restoreLink = !compact.matches && document.activeElement === menu;
    menu.hidden = !compact.matches;
    setOpen(!compact.matches);
    if (restoreMenu) menu.focus();
    if (restoreLink) links.querySelector("a[href], button:not([hidden])")?.focus();
}

menu.addEventListener("click", () => setOpen(links.hidden));
document.addEventListener("keydown", event => {
    if (event.key === "Escape" && !menu.hidden && !links.hidden) {
        setOpen(false);
        menu.focus();
    }
});
compact.addEventListener("change", syncMenu);
syncMenu();
