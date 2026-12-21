# Interface contract

The website content library separates editorial language from the private workspace language. Keep saved draft and published versions distinguishable, include revision numbers, show validation errors and require a separate publish operation. Preserve system access controls and illustration disclosures across branding changes.
Use configurable CSS variables for primary #B51030, dark red #930D27, surface white and background #F5F6FA. Use original icons/assets with recorded licenses. Platform pages emphasize businesses, billing and support; business pages group POS, purchases, stock, accounts and reports. Keep current business/branch visible and require explicit context selection when ambiguous.

Use a collapsible sidebar, mobile navigation, profile and notification access. Dashboard cards show date range, branch, currency and actual computed values. Show zero only for a valid empty aggregate; distinguish loading, permission denial and failure. Charts need text/table equivalents. Responsive tables preserve identifiers, totals and main actions; expose filters, pagination and export scope.

POS opens scanner focus, preserves keyboard navigation across results/cart/tender and supports fullscreen, hold/resume and retry with the same checkout key. Display server validation beside its field, focus the first error and retain input. Confirm destructive or irreversible workflow actions. Label controls, expose focus, avoid color-only status and test contrast in both themes.

Translate visible strings, pluralization, validation and print labels. Test Bangla glyph coverage, long product names and locale-specific dates/currency. Provide 58 mm, 80 mm and A4 print styles, hide navigation and preview before browser print. Record physical printer results per device before making hardware claims.

## UI-09 · Shared panel components

Use static/app.css for workspace and operator tokens. Keep the root crimson fallback #b51030 and configured body branding. Prefer Segoe UI Variable Text and installed Noto Sans Bengali, Hind Siliguri or Nirmala UI. No remote font requests. Language is a header disclosure with an explicit Apply action. Use native controls for keyboard and forced colour support.

- shop_nav groups only granted destinations, reusing the same links for search and the guide. Group captions are bilingual. Keep operator navigation separate.
- Open the bell on Home for the latest announcements. On other business pages the bell links to the corresponding Home section. There is no invented read status or unread count.
- For accounting confirmation keep the original server form. data-confirm supplies the effect text. Cancel is the initial focus. Use requestSubmit with the original button after confirmation. Never duplicate financial requests.
- Theme changes use transient status feedback. Validation and posting errors must remain available after any toast disappears. Skeletons are visual only and tied to pending requests. Sticky headings apply to qualifying panels on larger screens. Public marketing and paper templates retain their separate styles.
