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

// Do not persist drafts or payment details when switching languages.
{
    const switcher = document.querySelector(".bar .locale");
    const watched = "#station [data-action], #station #sale-wallet, form[data-language-guard]";
    const changed = new Set();
    function track(event) {
        const field = event.target;
        if (field.closest(watched) && field.matches("input,select,textarea")) {
            changed.delete(field);
            changed.add(field);
        }
    }
    function unsaved(field) {
        if (!field.isConnected || field.disabled || field.type === "hidden") return false;
        if (field.tagName === "SELECT") {
            const original = Array.from(field.options).findIndex(option => option.defaultSelected);
            return field.selectedIndex !== Math.max(0, original);
        }
        if (field.matches("[type=checkbox],[type=radio]")) return field.checked !== field.defaultChecked;
        return field.validity.badInput || field.value !== field.defaultValue;
    }
    if (switcher && document.querySelector(watched)) {
        document.addEventListener("input", track);
        document.addEventListener("change", track);
        document.addEventListener("submit", event => {
            if (event.target !== switcher || event.defaultPrevented) return;
            const edited = Array.from(changed).reverse().find(unsaved);
            if (!edited) return;
            const prompt = document.documentElement.lang === "bn"
                ? "ভাষা বদলালে এই ফর্মে লেখা তথ্য মুছে যাবে। তবুও ভাষা বদলাবেন?"
                : "Switching language will discard your unsaved changes. Switch anyway?";
            if (!window.confirm(prompt)) {
                event.preventDefault();
                if (edited.getClientRects().length) edited.focus();
            }
        });
    }
}
