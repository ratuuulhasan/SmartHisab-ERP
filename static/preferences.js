const toggle = document.querySelector("#theme");
if (toggle) {
    let toastTimer;
    let dark = false;
    try {
        const saved = localStorage.getItem("smarthisab-theme");
        if (saved) dark = saved === "dark";
    } catch {}
    function showTheme() {
        document.documentElement.dataset.theme = dark ? "dark" : "light";
        toggle.setAttribute("aria-pressed", String(dark));
        toggle.title = dark ? toggle.dataset.light : toggle.dataset.dark;
    }
    showTheme();
    toggle.hidden = false;
    toggle.addEventListener("click", () => {
        dark = !dark;
        showTheme();
        const toast = document.querySelector('#feedback');
        if (toast) {
            const bn = document.documentElement.lang === 'bn';
            toast.hidden = false;
            toast.textContent = dark
                ? (bn ? 'ডার্ক থিম চালু হয়েছে' : 'Dark theme on')
                : (bn ? 'হালকা থিম চালু হয়েছে' : 'Light theme on');
            clearTimeout(toastTimer);
            toastTimer = setTimeout(() => { toast.hidden = true; }, 2600);
        }
        try { localStorage.setItem("smarthisab-theme", dark ? "dark" : "light"); } catch {}
    });
}
document.querySelector("[data-print]")?.addEventListener("click", () => window.print());
