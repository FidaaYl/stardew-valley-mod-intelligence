# UI Audit: Previous GUI vs. Commercial Desktop Mod Manager

This document audits the previous GUI implementation against the professional desktop standards established for Phase 22, referencing the target architectural direction shown in the reference design.

---

## 1. Website-First vs. Desktop-First Attributes
- **Previous Flaw**: The previous interface behaved like a responsive web application (hero banners, fluid full-width cards, vertical scrolling body, website-style header).
- **Desktop Standard**: A true native desktop mod manager features a fixed-dimension application shell, a compact persistent toolbar with window controls and profile selector, fixed-height viewports with internal panel scrollbars, and a list+details split view.

## 2. Generic AI-Generated UI Tropes
- **Previous Flaw**: Presenting generic SaaS-style analytics widgets, arbitrary health scores ('Health 94%'), friendly AI greeting banners ('Your mods are in great shape!'), and floating glowing elements.
- **Desktop Standard**: Concrete, purposeful diagnostic information. Displays actual detected versions (SMAPI v4.1.8, Stardew Valley v1.6.14), exact mod counts (287 installed, 264 enabled, 23 disabled), concrete conflict counts (3 conflicts), and direct actionable controls.

## 3. Excessive and Bloated Cards
- **Previous Flaw**: Wrapping every single metric, navigation item, and mod row in bulky card containers with oversized padding (16-24px) and large border radiuses (16-24px / rounded-3xl).
- **Desktop Standard**: Dense list rows (38-44px row height), crisp borders (1px, 6-8px radius), compact table headers, and dedicated inspector panes that maximize information density for collections of 300+ mods.

## 4. Excessive Gradients and Glowing Borders
- **Previous Flaw**: Heavy neon cyan/purple/green background gradients and box-shadow glows around cards that added visual noise and reduced legibility.
- **Desktop Standard**: Deep matte charcoal/slate surfaces (#0c0f17, #131822, #18202e) with subtle 1px border dividers (#232d3f). Color is reserved strictly for semantic state (emerald for enabled/compatible, amber for conflicts/warnings, crimson for errors) and a restrained warm Stardew amber accent (#f59e0b) for active selection.

## 5. Typography Hierarchy and Legibility
- **Previous Flaw**: Disproportionately large display headers, inconsistent line heights, and lack of visual distinction between mod titles and metadata.
- **Desktop Standard**: Clean typographic hierarchy using Inter / Windows native system font:
  - App brand: 14px SemiBold
  - View title: 20px Bold (#f3f4f6)
  - Mod title: 13.5px SemiBold (#f3f4f6)
  - Tags / mechanisms: 11.5px Medium (#9ca3af)
  - Metadata / dates: 11px Regular (#6b7280)
  - Badges / chips: 11px Medium with letter-spacing

## 6. Spacing Scale and Density
- **Previous Flaw**: 24-32px gaps between UI elements, causing extreme scrolling fatigue and only showing 3-4 mods per screen on standard 1080p displays.
- **Desktop Standard**: Strict 4pt/8pt mathematical spacing scale (4px, 8px, 12px, 16px). Lists display 10-14 mods simultaneously within viewport at 1080p, with complete metadata visible at a glance.

## 7. Visual Hierarchy and Priority of Information
- **Previous Flaw**: Secondary actions and decorative illustrations dominated visual weight, while critical mod manager actions (enable/disable toggle, update notice, conflict warning) were buried.
- **Desktop Standard**: The primary mod list and active inspector take 90% of screen estate. The status, version, conflicts, and enable state are immediately visible in dedicated table columns.

## 8. Decorative Noise and Character Encoding
- **Previous Flaw**: Random floating blur circles, decorative illustrations, and corrupted UTF-8 emoji strings (e.g., 'dYO', 'o"', '?') due to terminal/web encoding mismatch.
- **Desktop Standard**: 100% clean, crisp SVG vector icons (custom inline SVGs) for all navigation, actions, and status indicators. Zero broken emoji or superfluous non-functional decorative art.

## 9. Desktop Window and Operating System Behavior
- **Previous Flaw**: Relying on web browser viewport semantics, lack of titlebar window drag/controls, missing keyboard shortcuts, and absence of desktop context menus.
- **Desktop Standard**:
  - Integrated titlebar with minimize, maximize, and close controls.
  - Global search accessible via `Ctrl+K`.
  - Native file and directory pickers (`DesktopBridge.select_folder`).
  - Native-feeling desktop context menus on right-click or three-dot buttons.

## 10. Component Duplication and Fragmented Code
- **Previous Flaw**: Modal drawers, buttons, and badges styled independently with inline style overrides across different views.
- **Desktop Standard**: Unified design token library (`design_system.css`) defining reusable primitives: `.btn`, `.badge`, `.chip`, `.table-row`, `.inspector-tab`, `.split-pane`, and `.context-menu`.

## 11. Inconsistent UI Controls
- **Previous Flaw**: Mixed toggle switches, varied button border radiuses, and disparate badge styles across screens.
- **Desktop Standard**: Standardized switch component with smooth slide transition, uniform badge styling (subtle tinted background + border + semantic dot), and consistent icon-button sizing (28x28px or 32x32px).

## 12. Lack of List + Details Split View
- **Previous Flaw**: Clicking a mod either did nothing or popped open a full modal dialog that blocked the list and interrupted workflow.
- **Desktop Standard**: Split View (Left pane: dense filterable mod list; Right pane: persistent Mod Details Inspector with compact tabs: Overview, Dependencies, Assets, Conflicts, Files, History). Selecting any mod in the list instantly updates the inspector without losing list position.

## 13. Backend Disconnect and Data Grounding
- **Previous Flaw**: Static placeholder strings and hardcoded status indicators disconnected from the underlying engine models.
- **Desktop Standard**: Direct wiring to `ModIntelligenceEngine` and `DesktopBridge` returning real mod metadata, exact dependency trees, asset conflict provenance, profile switches, and SMAPI dry-run reports.
