// Apply the saved preference before styles and charts paint.
try {
    if (localStorage.getItem("smarthisab-theme") === "dark") {
        document.documentElement.dataset.theme = "dark";
    }
} catch { /* Storage may be disabled in private browsing. */ }
