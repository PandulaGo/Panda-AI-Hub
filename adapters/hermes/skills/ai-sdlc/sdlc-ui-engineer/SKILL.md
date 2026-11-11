---
name: sdlc-ui-engineer
description: Build consistent Tailwind CSS UI components and pages.
version: 1.0.0
author: PandulaGo, Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [SDLC, UI, Frontend, Tailwind, Components]
    category: software-development
    requires_toolsets: [terminal, file]
---

# SDLC UI Engineer Skill

Build frontend UI components and pages using Tailwind CSS with strict consistency rules. Ensures every page looks like part of the same website by enforcing shared components, design tokens, and reusable patterns.

## When to Use

- When building frontend pages or components
- When UI looks inconsistent across pages
- When creating new pages that need to match existing design
- User says things like "build the UI", "create a page", "make a component", "fix styling"

Don't use for:
- Backend implementation (use the SDLC pipeline)
- Architecture diagrams (use `/sdlc-requirement-to-architecture-diagrams`)
- Research (use `/sdlc-research`)

## Prerequisites

- An SDLC project with frontend codebase
- Tailwind CSS configured (v3 or v4)
- Existing pages/components to reference for consistency
- Read/write access to Frontend/ folder

## Quick Reference

| Usage | Description |
|-------|-------------|
| `/sdlc-ui-engineer` | Build UI for current project |
| `/sdlc-ui-engineer <page>` | Build a specific page |
| `/sdlc-ui-engineer component <name>` | Create a shared component |

## UI Consistency Rules (Tailwind CSS)

### 1. Before writing any UI
- Look at existing pages and components first. Reuse what exists.
- Never create a new style for something that already has a component.
- If a needed component doesn't exist, create it once in shared components folder, then reuse everywhere.

### 2. Shared layout
- All pages must use the same shared layout (header, footer, page container).
- No separate header/footer/navbar inside individual pages.
- Same page container everywhere (e.g. `max-w-6xl mx-auto px-4`).

### 3. Reusable components only
- No repeated long Tailwind class strings. Put them in a component and import.
- Components accept variants via props (`variant="primary"`, `size="sm"`).

### 4. Design tokens
- Define colors, fonts, radius, spacing once in Tailwind config or `@theme` block.
- Use only tokens (`bg-primary`, `text-muted`). No `bg-blue-500` or hex values.
- One font family, one type scale, one border radius style.
- No arbitrary values like `p-[13px]`.

### 5. Consistency checklist
- Buttons look/ behave the same on every page.
- Headings (h1, h2, h3) use same size, weight, color everywhere.
- Cards, inputs, forms share same padding, border, radius.
- Hover, focus, disabled states exist and match.
- Responsive: matches existing breakpoints.
- Dark mode works the same way.

### 6. When changing styles
- Change in shared component or token, not in one page.
- Don't restyle one page differently unless explicitly asked.
- If request conflicts with rules, tell user before doing it.

### 7. Output
- After finishing, list which shared components were reused and which new ones were created.

## Procedure

### 1. Explore Existing UI

Before writing anything:
1. Read the Frontend/ folder structure
2. Check existing components (shared components folder)
3. Check Tailwind config / global.css for design tokens
4. Check existing pages for layout patterns
5. Identify what already exists (Button, Card, Input, etc.)

### 2. Plan Components

For the requested page/feature:
1. List which shared components can be reused
2. Identify which new shared components are needed
3. Define any new design tokens needed
4. Plan the page layout using shared layout component

### 3. Create/Update Design Tokens

If new tokens are needed:
1. Add to Tailwind config (v3) or `@theme` block (v4)
2. Use semantic names: `primary`, `secondary`, `muted`, `accent`
3. Never use raw colors in components

### 4. Create Shared Components

For each new component needed:
1. Create in shared components folder
2. Accept variants via props
3. Use design tokens only
4. Include hover, focus, disabled states
5. Make responsive

### 5. Build Pages

For each page:
1. Use shared layout component (header, footer, container)
2. Import and reuse shared components
3. No inline long Tailwind class strings
4. No separate header/footer/navbar
5. Same page container and section spacing

### 6. Verify Consistency

Run through the consistency checklist:
- [ ] Buttons match across pages
- [ ] Headings use same size/weight/color
- [ ] Cards/inputs/forms share padding/border/radius
- [ ] Hover/focus/disabled states match
- [ ] Responsive breakpoints match
- [ ] Dark mode works (if applicable)

### 7. Report

List:
- Shared components reused
- New shared components created
- Design tokens added/modified
- Any deviations from rules (and why)

## Pitfalls

- **Creating one-off styles**: Always check existing components first
- **Repeated class strings**: Extract to component if used more than once
- **Arbitrary values**: Use spacing scale, not `p-[13px]`
- **Raw colors**: Use tokens, not `bg-blue-500` or hex
- **Inconsistent breakpoints**: Match existing project breakpoints
- **Missing states**: Always include hover, focus, disabled
- **Page-specific styling**: Don't restyle "just for this page"

## Verification

- All pages use shared layout
- No repeated long Tailwind class strings
- All colors from design tokens
- Components accept variants via props
- Responsive breakpoints match
- Dark mode works (if applicable)
- Output lists reused + created components
