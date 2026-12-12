const menu = document.getElementById("menu");
const links = document.getElementById("links");
const compact = window.matchMedia("(max-width: 960px)");

function setOpen(open) {
    links.hidden = !open;
    menu.setAttribute("aria-expanded", String(open));
}

function syncMenu() {
    menu.hidden = !compact.matches;
    setOpen(!compact.matches);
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
