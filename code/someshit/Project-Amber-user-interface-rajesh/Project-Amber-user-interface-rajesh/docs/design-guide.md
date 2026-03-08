# Sunrise Society — Design guide

Single reference for spacings, colors, typography, and reusable UI patterns on the main site. Use this when building or updating templates so new UI matches the dashboard, sidebars, and forms.

---

## Quick reference

- **Palette:** `static/css/palette.css` — same oklch values as admin (UNFOLD in `config/settings.py`). Base = neutrals, Primary = brand (green/gold).
- **Font:** **Work Sans** for body and UI; **Material Symbols Outlined** for icons. Both loaded in `templates/base.html`.
- **Tailwind:** Config lives in `templates/base.html` (inline script). Colors `primary` and `base` are extended from palette CSS variables; `shadow-soft` is custom.
- **Legacy CSS:** `static/css/base.css` defines semantic vars and classes (`.card`, `.btn`, `.form-group`, `.badge`, `.message-*`) that use the palette.

---

## 1. Spacings

### Tailwind scale in use

| Token | Value | Use |
|-------|--------|-----|
| 1 | 4px | Tight gaps, icon padding |
| 2 | 8px | Small gaps (icon + text) |
| 3 | 12px | Inline spacing, small padding |
| 4 | 16px | Card/panel inner padding, main content padding |
| 6 | 24px | Between sections in a column |
| 8 | 32px | Large gaps |
| 10 | 40px | Nav / header spacing |

**Content width:** Main area uses `px-4 lg:px-10` for horizontal padding. Do not use arbitrary values like `px-[8rem]`; stick to the scale.

### Recommendations

- **Card/panel inner:** `p-4` (default) or `p-5` / `p-6` for larger blocks (e.g. notices, right sidebar).
- **Between sections in a column:** `gap-6` or `space-y-4` / `space-y-6`.
- **Inline (icon + text, list items):** `gap-2`, `gap-3`.
- **Nav / link groups:** `gap-6`, `gap-8`.

### base.css

- **`.card`:** `padding: 1rem 1.5rem` (16px 24px), `margin-bottom: 1rem`.
- **`.form-group`:** `margin-bottom: 1rem`; use for traditional form layouts (e.g. login).

---

## 2. Colors

### Palette source

`static/css/palette.css` defines `--color-base-*` and `--color-primary-*` (oklch). Same as admin UNFOLD in `config/settings.py`.

### Token → usage

| Token | Tailwind / CSS | Usage |
|-------|----------------|--------|
| Body text | `text-base-900` / `--text` | Headings, primary content |
| Muted / secondary | `text-base-500`, `text-slate-500` / `--muted` | Captions, labels, secondary text |
| Borders | `border-base-200`, `border-slate-200` / `--border` | Card borders, dividers |
| Primary actions | `bg-primary`, `text-primary` / `--primary` | Buttons, links, icons |
| Primary tint | `bg-primary/10`, `border-primary/20` | Backgrounds, subtle borders |
| Surfaces (light) | `bg-white`, `bg-base-50` | Cards, panels |
| Surfaces (dark) | `dark:bg-slate-900`, `dark:border-slate-700` | Dark mode panels |

### Base (neutrals)

`--color-base-50` … `--color-base-950`. Tailwind: `text-base-900`, `bg-base-50`, `border-base-200`, etc.

### Primary (brand)

`--color-primary-50` … `--color-primary-950`. Tailwind: `bg-primary`, `text-primary`, `bg-primary/10`, `border-primary/20`.

### Dark mode

Use Tailwind dark: variants with slate where base scale is not extended: `dark:bg-slate-900`, `dark:text-white`, `dark:border-slate-700`, `dark:text-slate-400`.

---

## 3. Typography

### Fonts

- **Body / UI:** Work Sans (weights 300, 400, 500, 600, 700). Set in `templates/base.html` and Tailwind theme.
- **Icons:** Material Symbols Outlined (default wght 400, opsz 24). Use class `material-symbols-outlined`; add `is-filled` for filled variant.

### Scale

Use Tailwind: `text-xs`, `text-sm`, `text-base`, `text-lg`, `text-xl`. Do **not** use invalid classes like `text-s` or `text-m`.

### Weights

- `font-normal` (400)
- `font-medium` (500)
- `font-semibold` (600)
- `font-bold` (700)

### Usage

- **Page / section titles:** `text-lg` or `text-xl` + `font-bold` + `text-base-900 dark:text-white`.
- **Body:** `text-sm` or `text-base`.
- **Captions / labels:** `text-xs`.
- **Small caps labels** (e.g. “Pinned Notice”, “Poll of the Day”): `text-[10px] font-bold uppercase tracking-wider` (and optionally `tracking-widest` for pills).

### Line height

Default 1.5; use `leading-relaxed` for longer body text.

---

## 4. UI elements and components

| Element | Implementation | Notes |
|--------|----------------|-------|
| **Card (panel)** | Tailwind: `bg-white dark:bg-slate-900 rounded-xl p-4 shadow-soft border border-slate-200 dark:border-slate-800`. Or base: `.card`. | Prefer Tailwind for dashboard/sidebar panels; use `.card` for simple content blocks (e.g. login). |
| **Card (more padding)** | Same as above with `p-5` or `p-6`. | Notices block, right sidebar sections. |
| **Primary button** | base: `.btn`. Tailwind: `bg-primary text-white px-4 py-2 rounded-lg font-medium hover:bg-primary/90`. | Use Tailwind for inline actions (e.g. Send); `.btn` for form submit. |
| **Secondary / ghost button** | `rounded-lg px-4 py-2 bg-primary/10 text-primary font-medium hover:bg-primary/20` or `border border-slate-200 dark:border-slate-700 ... hover:bg-slate-50 dark:hover:bg-slate-800`. | Quick links, nav-style actions. |
| **Icon button** | `rounded-lg h-10 w-10 flex items-center justify-center ...` or `rounded-full size-10` for FAB. | Notifications, profile, chat toggle. |
| **Text input** | base: `.form-group input`. Tailwind: `px-3 py-2 rounded-lg border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 focus:outline-none focus:ring-2 focus:ring-primary text-sm`. | Tailwind for widgets (e.g. chat); `.form-group` for full forms. |
| **Section label (small caps)** | `text-sm font-bold uppercase tracking-wider text-slate-500` or `text-base-500`. | “Community Notices”, “Upcoming Meetings”. |
| **Badge / pill** | base: `.badge`. Tailwind: `text-[10px] font-bold uppercase tracking-widest px-2 py-1 rounded-full` (e.g. “Poll of the Day”). | Small status or category labels. |
| **Link (inline)** | `text-primary hover:underline` or `text-primary hover:bg-primary/5 rounded-lg ...`. | Nav links, “All Announcements”. |
| **List row (clickable)** | `flex items-center gap-3 px-3 py-3 rounded-lg ... hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors`. | Sidebar nav, contact rows. |
| **Message (flash)** | base: `.message .message-success` / `.message-error` / `.message-info`. | Form errors, success banners. |
| **Avatar** | `rounded-full size-10 border-2 border-primary/20 bg-cover` or placeholder with initials. | Profile, comment authors. |

### Shadows

- **Cards / panels:** `shadow-soft` (custom in Tailwind theme) or `shadow-sm`.
- **Dropdowns / popovers:** `shadow-lg`.
- **Modals / chat window:** `shadow-xl` or `shadow-2xl`.
- **FAB:** `shadow-xl`.

---

## 5. Anti-patterns

- **Avoid** invalid Tailwind text sizes: `text-s`, `text-m` (use `text-sm`, `text-base`).
- **Avoid** hardcoded hex for text or borders (e.g. `#111418`, `#e5e7eb`). Use `text-base-900`, `border-base-200` or palette vars.
- **Avoid** arbitrary padding that bypasses the scale (e.g. `px-[8rem]`). Use `px-4 lg:px-10` or other Tailwind spacing tokens.
- **Avoid** mixing a different primary (e.g. blue #137fec) with the shared palette; the site uses the admin palette (green/gold primary).

---

## 6. Component: Navbar

The top navigation bar is a full-width, sticky header. Template: `templates/partials/top_navbar.html` (included in `base.html`).

### Role

- Site branding (logo + title)
- Primary nav links (Notices, Forum, Documents) when authenticated
- Actions: notifications (with optional unread dot), profile avatar with dropdown (username, Logout)

### Structure

| Zone | Content | Classes / behavior |
|------|--------|--------------------|
| **Container** | `<header>` | `flex items-center justify-between whitespace-nowrap border-b border-base-200 dark:border-b-slate-700 bg-white dark:bg-slate-900 px-4 lg:px-10 py-3 sticky top-0 z-50` |
| **Left** | Brand (icon + site name) | `flex items-center gap-8 grow`. Brand: `flex items-center gap-3 text-primary`; icon `material-symbols-outlined text-3xl leading-none`; title `text-base-900 dark:text-white text-lg font-bold tracking-[-0.015em]` |
| **Center** | Nav links | `hidden md:flex items-center gap-9`. Links use default anchor styling; can use `text-base-900 dark:text-white` + `hover:text-primary` for consistency. |
| **Right** | Icon buttons + profile | `flex flex-1 justify-end gap-6 items-center`. Notification button; profile avatar; dropdown. |

### Spec

- **Padding:** `px-4 lg:px-10 py-3` (no arbitrary values).
- **Border:** `border-b border-solid border-base-200 dark:border-b-slate-700`.
- **Background:** `bg-white dark:bg-slate-900`.
- **Sticky:** `sticky top-0 z-50` so it stays on top when scrolling.
- **Brand icon:** Material Symbol (e.g. `domain`), `text-3xl leading-none`, `text-primary`.
- **Site title:** `text-lg font-bold tracking-[-0.015em]`, `text-base-900 dark:text-white`.
- **Nav links:** Shown only when authenticated; hidden on small screens (`hidden md:flex`), `gap-9`. Use `text-sm font-medium transition-colors`. Default: `text-base-600 dark:text-base-400 hover:text-primary`. **Active tab:** `text-primary` when the current page belongs to that section (e.g. `request.resolver_match.namespace == 'notices'` for Notices).
- **Icon button (e.g. notifications):** `rounded-lg h-10 w-10 flex items-center justify-center bg-slate-100 dark:bg-slate-800 text-base-900 dark:text-white hover:bg-slate-200 dark:hover:bg-slate-700 transition-colors`. Unread dot: `absolute top-2 right-2 h-2 w-2 rounded-full bg-red-500`, hidden when count is 0.
- **Avatar:** `rounded-full size-10 border-2 border-primary/20 bg-cover bg-center bg-no-repeat`.
- **Profile dropdown:** `absolute right-0 mt-2 w-44 bg-white dark:bg-slate-900 rounded-xl shadow-lg border border-slate-200 dark:border-slate-700 overflow-hidden z-50`. Username row: `px-4 py-3 text-sm font-medium` (display only). Logout: form with button `w-full text-left px-4 py-3 text-sm font-medium text-red-600 hover:bg-red-50 dark:hover:bg-red-900/20`.

### Navbar snippet (structure only)

```html
<header class="flex items-center justify-between whitespace-nowrap border-b border-solid border-base-200 dark:border-b-slate-700 bg-white dark:bg-slate-900 px-4 lg:px-10 py-3 sticky top-0 z-50">
  <div class="flex items-center gap-8 grow">
    <a href="/" class="flex items-center gap-3 text-primary">
      <span class="material-symbols-outlined text-3xl leading-none">domain</span>
      <h2 class="text-base-900 dark:text-white text-lg font-bold tracking-[-0.015em]">Site name</h2>
    </a>
    <nav class="hidden md:flex items-center gap-9">
      <a href="/notices/" class="text-base-900 dark:text-white hover:text-primary">Notices</a>
      <!-- more links -->
    </nav>
  </div>
  <div class="flex flex-1 justify-end gap-6 items-center">
    <button type="button" class="rounded-lg h-10 w-10 flex items-center justify-center bg-slate-100 dark:bg-slate-800 text-base-900 dark:text-white hover:bg-slate-200 dark:hover:bg-slate-700 transition-colors" aria-label="Notifications">
      <span class="material-symbols-outlined">notifications</span>
    </button>
    <div class="relative">
      <button type="button" class="rounded-full size-10 border-2 border-primary/20 bg-slate-200 bg-cover bg-center" aria-label="Profile"></button>
      <div class="hidden absolute right-0 mt-2 w-44 bg-white dark:bg-slate-900 rounded-xl shadow-lg border border-slate-200 dark:border-slate-700 overflow-hidden z-50">
        <div class="px-4 py-3 text-sm font-medium text-base-900 dark:text-white">Username</div>
        <form method="post" action="/accounts/logout/"><button type="submit" class="w-full text-left px-4 py-3 text-sm font-medium text-red-600 hover:bg-red-50 dark:hover:bg-red-900/20">Logout</button></form>
      </div>
    </div>
  </div>
</header>
```

---

## 7. Component snippets

Copy-paste patterns for the most reused components.

### Navbar

See **Section 6. Component: Navbar** for full spec and structure. Template: `templates/partials/top_navbar.html`.

### Panel card

```html
<div class="bg-white dark:bg-slate-900 rounded-xl p-4 shadow-soft border border-slate-200 dark:border-slate-800">
  <!-- content -->
</div>
```

For more padding use `p-5` or `p-6`.

### Primary button (Tailwind)

```html
<button type="button" class="bg-primary text-white px-4 py-2 rounded-lg font-medium hover:bg-primary/90 transition-colors">
  Label
</button>
```

### Secondary / link-style button

```html
<a href="#" class="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-primary/10 text-primary font-medium hover:bg-primary/20 transition-colors">
  <span class="material-symbols-outlined text-lg">icon_name</span>
  Label
</a>
```

### Text input (Tailwind)

```html
<input type="text" placeholder="Placeholder"
  class="w-full px-3 py-2 rounded-lg border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 focus:outline-none focus:ring-2 focus:ring-primary text-sm" />
```

### Section header

```html
<h3 class="font-bold text-sm uppercase tracking-wider text-slate-500 mb-4">Section title</h3>
```

---

## 8. Layout structure review (Dashboard, Meetings, FAQ)

How these pages are structured and where they diverge. Use this to align patterns and fix inconsistencies.

### Base layout (shared)

- **Main:** `main` has `py-8 px-4 lg:px-10`; inner grid is `grid-cols-1 md:grid-cols-12 gap-8 max-w-[1280px]`.
- **Content column:** `#main-content`, `md:col-span-6`, `flex flex-col gap-6`. All page content is direct children; vertical spacing between blocks comes from this `gap-6` only.
- **Sidebars:** Left `md:col-span-3`, right `md:col-span-3`; both `sticky top-[100px]`, `flex flex-col gap-6`.

### Dashboard

- **Structure:** Flat list of three blocks (no wrapper): (1) Community Notices partial, (2) Poll carousel `#poll-carousel`, (3) Quick links `.card`.
- **No page title:** No `<h1>`; the first visible heading is “Community Notices” (h3) inside the notices partial.
- **Spacing:** Entirely from parent `gap-6`; no extra section wrappers or headings.
- **Recommendation:** Add a single `<h1>` at the top (e.g. “Dashboard” or “Home”) for hierarchy and accessibility, or treat “Community Notices” as the de facto page heading and document that pattern.

### Meetings

- **List (`meeting_list.html`):**
  - Top: tab switcher (Upcoming / Completed) in a `glass-card` with two buttons.
  - Body: `flex flex-col gap-6` wrapping one block per meeting; each block is a full card (glass-card, `p-6`) with category badge, title, date badge, time/location grid, agenda preview. RSVP/Calendar buttons are `hidden`.
  - **No page title:** No `<h1>`.
  - **Duplicate markup:** Upcoming and past meetings use the same card markup in two separate `{% for %}` loops; consider a single list or a shared partial (e.g. `meeting_card.html`) to avoid drift.
  - **Empty state:** Both loops show “No upcoming meetings.”; the past-meetings loop should say “No past meetings.” (or similar).
  - **Design tokens:** Uses `text-[#111418]` for title; prefer `text-base-900 dark:text-white` per design guide.
- **Detail (`meeting_detail.html`):**
  - One `.card` (legacy base.css) with category, `<h1>`, muted meta, description. Then “Meeting notes” `<h2>` and a list of note cards or “No meeting notes.” Then “Back to meetings” link.
  - **Inconsistency:** List page uses glass-card + Tailwind; detail uses `.card` / `.muted` and no design tokens. Consider reusing the same card/typography patterns as the list or the shared `meeting_card.html` partial (which currently uses different class names and is not used by the list).

### FAQ

- **List (`faq_list.html`):**
  - **Hero:** One block: “How can we help you today?” — `glass-card p-8 rounded-2xl`, centered, with search input and “Popular” links. Good, clear hero.
  - **Body:** `grid grid-cols-1 gap-8`. Category filter links live in a `<p class="my-[2px]">` (arbitrary margin). Then one `<section>` per category: each has an `<h3>` with icon and a `glass-card` with `divide-y` containing `<details>`/`<summary>` per FAQ.
  - **No top-level page title:** The hero “How can we help you today?” acts as the main heading; no separate `<h1>` (consider adding an `<h1>` and making the hero text a subheading or leaving as-is and documenting).
  - **Logic:** Sections are driven by `{% for category in categories %}`; inside, FAQs are filtered with `{% if faq.category == category %}`. That works but is O(n×m); fine for small data.
- **Detail (`faq_detail.html`):**
  - Single `.card`, `<h1>`, muted category, answer, “Back to FAQ” link. Minimal; uses legacy `.card`/`.muted`. Title block says “Building Management”; should match site name (e.g. “Sunrise Society”).

### Cross-cutting issues

| Issue | Where | Recommendation |
|-------|--------|----------------|
| **Page title (h1)** | Dashboard, meetings list, FAQ list have no `<h1>` | Add one per page (e.g. “Dashboard”, “Meetings”, “FAQ”) or document the exception (e.g. FAQ hero as h1). |
| **Site name in `<title>`** | “Sunrise Housing Society”, “Building Management” in some templates | Standardize on “Sunrise Society” (or chosen product name) in all `{% block title %}`. |
| **Hardcoded colors** | Meetings list: `text-[#111418]` | Replace with `text-base-900 dark:text-white`. |
| **Legacy vs Tailwind** | Meeting detail, FAQ detail use `.card` / `.muted`; list pages use glass-card + Tailwind | Prefer design-guide tokens and Tailwind for new or refactors; or define `.card` in base.css to match panel style. |
| **Meetings: two card UIs** | `meeting_list.html` inlines cards; `partials/meeting_card.html` exists with different structure | Unify: either use one partial for list (and optionally detail) or delete the unused partial. |
| **Arbitrary spacing** | FAQ: `my-[2px]` on filter row | Use Tailwind scale (e.g. `mb-2` or `gap-2`) instead of arbitrary values. |

**Applied (layout pass):** Page titles (h1) added to Dashboard, Meetings, FAQ list. Site name standardized to “Sunrise Society” in all `{% block title %}`. Meetings list: `text-[#111418]` → `text-base-900 dark:text-white`; past-meetings empty state set to “No past meetings.”; card markup extracted to `meetings/partials/meeting_list_card.html` (single loop partial). Meeting detail and FAQ detail: panel card + design tokens; FAQ list: `my-[2px]` → `mb-2`. Meetings view: `description_list` built from non-empty lines only.

### Recommended page structure (pattern)

For list/dashboard-style pages, a consistent pattern:

1. **Optional page title:** `<h1 class="text-xl font-bold text-base-900 dark:text-white mb-4">Page name</h1>` (or sr-only if hero is the visual title).
2. **Sections:** Each major block in a `<section>` or a div with a clear heading (e.g. design-guide “Section header”).
3. **Spacing:** Rely on parent `gap-6`; use `space-y-4` or `gap-4` only inside a section for sub-blocks.
4. **Cards:** Use one of: design-guide panel card (Tailwind), `glass-card` (dashboard/meetings/FAQ), or `.card` (legacy). Prefer one pattern per app or per page type.

---

## 9. Component review: Community Notices & Polls

### Community Notices

**Location:** `notices/templates/notices/partials/notices.html`. Used on the dashboard.

**Structure:** Panel card with section heading “Community Notices” + icon, list of notices (pinned styled with left border + badge, non-pinned with bullet + title/snippet), “All Announcements” link.

**Design alignment**
- **Section label:** Uses `text-slate-500`; design guide recommends `text-base-500` or `text-slate-500` for section labels. OK.
- **Pinned notice:** Uses `bg-blue-50 dark:bg-blue-900/10` (blue). Design guide: avoid mixing a different primary; use primary tint (e.g. `bg-primary/10`) for consistency.
- **Body truncation:** Uses `truncatewords:30` on `notice.body`. If body contains HTML, use `truncatewords_html:30` to avoid broken tags.
- **Clickability:** Non-pinned rows have `cursor-pointer` but no link; pinned block has no link. Add links to `notices:detail` so clicking opens the notice.

**Recommendations:** Use `truncatewords_html` for body; use primary tint for pinned style; make each notice (pinned and non-pinned) a link to the notice detail page. Prefer `text-base-*` for headings/captions for palette consistency.

### Polls (Poll of the Day carousel)

**Location:** `core/templates/core/partials/poll_carousel.html` (and `poll_carousel_empty.html`). Loaded into `#poll-carousel` on the dashboard via HTMX.

**Structure:** Gradient card with decorative icon, “Poll of the Day” pill, title, description, radio form (styled as selectable cards), vote count + days left, Prev/Next carousel controls.

**Design alignment**
- **Panel:** Uses `shadow-soft`, `rounded-xl`, `border-primary/20`, gradient from primary—matches guide.
- **Pill:** `text-[10px] font-bold ... rounded-full` matches “Badge / pill” in guide.
- **Title/description:** Uses `text-slate-900`, `text-slate-600`; guide prefers `text-base-900`, `text-base-600` for consistency with palette.
- **Option cards:** Use `text-slate-700`, `text-slate-300`; can use `text-base-700` / design tokens for dark mode.

**Issues**
- **Dead code:** A second, hidden `<button>` block (duplicate of the label content) is present; remove it.
- **Checked state:** The “checked” span has both `text-primary` and `text-slate-300`; the icon should be `text-primary` only.
- **Prev/Next:** No disabled state at first/last poll; consider disabling or hiding Prev when `index == 0` and Next when at last poll to avoid no-op swaps.

**Accessibility:** Radio inputs are `sr-only` with visible card UI; labels are correctly associated. Form submits on change. Add `aria-label` to Prev/Next if the link text is not sufficient in context.

**Recommendations:** Remove duplicate hidden button; use design tokens for text where applicable; disable or hide Prev/Next at bounds; keep `fieldset`/`legend` in mind for the poll form (optional, for screen readers).

**Applied:** Notices: section label and body use design tokens; pinned block uses `bg-primary/10 dark:bg-primary/20` and links to detail; non-pinned rows are `<a>` to detail; `truncatewords_html:30` for body. Polls: duplicate hidden button removed; text uses `text-base-*` where applicable; Prev/Next show disabled state (grey, no hx-get) at first/last poll; carousel controls have `role="navigation"` and `aria-label="Poll carousel"`; empty state uses `border-slate-800` and `text-base-500`.
