const toggle = document.querySelector("#theme");
if (toggle) {
    let dark = window.matchMedia("(prefers-color-scheme: dark)").matches;
    try {
        const saved = localStorage.getItem("smarthisab-theme");
        if (saved) dark = saved === "dark";
    } catch {}
    function showTheme() {
        document.documentElement.dataset.theme = dark ? "dark" : "light";
        toggle.setAttribute("aria-pressed", String(dark));
    }
    showTheme();
    toggle.hidden = false;
    toggle.addEventListener("click", () => {
        dark = !dark;
        showTheme();
        try { localStorage.setItem("smarthisab-theme", dark ? "dark" : "light"); } catch {}
    });
}
document.querySelector("[data-print]")?.addEventListener("click", () => window.print());
