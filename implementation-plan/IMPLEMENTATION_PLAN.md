# Implementation Plan — `changes.md` Feature Set

> **Source of truth:** [`project architecture/changes.md`](../project%20architecture/changes.md)  
> **Prepared:** 2026-10-03  
> **Status:** Plan only — no code changes have been made yet

---

## Overview of Requested Changes

Three distinct features are requested:

| # | Feature | Scope |
|---|---------|-------|
| 1 | **Bulk Delete** — select and delete submissions on the History page | Backend + Frontend |
| 2 | **Tutorial / Hello World Snippet** — auto-show language starter code in the editor, dismiss on click or any non-Tab key | Frontend only |
| 3 | **Judge0 Acknowledgement** — credit badge in the bottom-left corner of the Login page | Frontend only |

---

## Feature 1 — Bulk Delete Submissions

### 1.1 What Needs to Change (Analysis)

#### Current State
- `HistoryPage.jsx` renders a list of `SubmissionCard` components — view-only, click opens detail.
- `SubmissionCard.jsx` is a simple card with no selection state.
- `submission.api.js` has only `runCode`, `listSubmissions`, `getSubmission` — no delete function.
- `submission.routes.js` has `GET /`, `GET /:id`, `POST /run` — no DELETE route.
- `submission.controller.js` has `run`, `list`, `getOne` — no delete handler.

#### What is Missing
- A `DELETE /api/submissions` backend route that accepts an array of IDs and deletes only documents belonging to `req.user.id`.
- A frontend API call function `deleteSubmissions(ids[])`.
- Selection state management on `HistoryPage`.
- A checkbox on each `SubmissionCard` (with "Select All" toggle in the header).
- A visible "Delete Selected" button that is only enabled when at least one card is checked.
- UX guard (confirmation dialog or disabled state) to prevent accidental deletion.
- After deletion, refresh the submissions list.

---

### 1.2 Backend Plan

#### File: `backend/controllers/submission.controller.js`

**Add** a new exported async handler `deleteMany`:

```
deleteMany = asyncHandler(async (req, res) => {
  const { ids } = req.body;   // array of submission _id strings
  // Validate: ids must be a non-empty array
  // Delete only docs that belong to req.user.id (security: never trust client-supplied ids alone)
  await Submission.deleteMany({ _id: { $in: ids }, student_id: req.user.id });
  res.json({ success: true, message: `Deleted ${ids.length} submission(s)` });
});
```

**Key design decisions:**
- Always AND the `student_id` filter — a user cannot delete another user's submissions.
- Accept array in request body (`ids: ["id1","id2",...]`).
- Return count confirmation in the response.

#### File: `backend/routes/submission.routes.js`

**Add** one new route (must come before `/:id` to avoid route conflicts):

```
router.delete("/", deleteMany);
```

Full updated route list:
```
router.use(verifyJWT);
router.post("/run", run);
router.get("/", list);
router.get("/:id", getOne);
router.delete("/", deleteMany);   // ← NEW
```

---

### 1.3 Frontend Plan

#### File: `frontend/src/api/submission.api.js`

**Add** one export:

```js
export const deleteSubmissions = (ids) =>
  axiosClient.delete("/submissions", { data: { ids } }).then((res) => res.data);
```

> **Note:** Axios DELETE with a body requires the `{ data: { ids } }` syntax.

---

#### File: `frontend/src/components/history/SubmissionCard.jsx`

**Change:** Accept two new props — `selected` (boolean) and `onSelect` (function).

Add a checkbox element inside the card. The checkbox must:
- Stop click propagation so clicking the checkbox does NOT trigger `onClick` (which opens detail view).
- Render visually outside the clickable content zone (e.g. left edge of the card).

**Proposed structure change:**
```
<div className="card fade-in" style={{ display: "flex", alignItems: "flex-start", gap: "0.75rem", padding: "1rem" }}>
  <input
    type="checkbox"
    checked={selected}
    onChange={onSelect}
    onClick={(e) => e.stopPropagation()}   // prevent card click
    style={{ marginTop: "0.25rem", accentColor: "var(--accent)", cursor: "pointer" }}
  />
  <div style={{ flex: 1, cursor: "pointer" }} onClick={onClick}>
    {/* existing card content stays exactly the same */}
  </div>
</div>
```

---

#### File: `frontend/src/pages/HistoryPage.jsx`

This file gets the most changes. Full plan:

**New state variables:**
```js
const [checkedIds, setCheckedIds] = useState(new Set());
const [deleting, setDeleting] = useState(false);
```

**Helper functions:**
```js
// Toggle one card's selection
const toggleCheck = (id) => {
  setCheckedIds(prev => {
    const next = new Set(prev);
    next.has(id) ? next.delete(id) : next.add(id);
    return next;
  });
};

// Select / deselect all
const toggleAll = () => {
  if (checkedIds.size === submissions.length) {
    setCheckedIds(new Set());       // deselect all
  } else {
    setCheckedIds(new Set(submissions.map(s => s._id)));  // select all
  }
};

// Bulk delete handler
const handleDelete = async () => {
  if (!window.confirm(`Delete ${checkedIds.size} submission(s)? This cannot be undone.`)) return;
  setDeleting(true);
  try {
    await deleteSubmissions([...checkedIds]);
    setSubmissions(prev => prev.filter(s => !checkedIds.has(s._id)));
    setCheckedIds(new Set());
    if (selected && checkedIds.has(selected._id)) setSelected(null);  // close detail if deleted
  } finally {
    setDeleting(false);
  }
};
```

**Header bar additions:**
- A "Select All / Deselect All" checkbox or button next to the existing `<h2>History</h2>`.
- A "Delete Selected (`n`)" button — styled `btn-error` (or a red variant of `btn-ghost`) — disabled when `checkedIds.size === 0` or `deleting === true`.

**Map change:**
```jsx
{submissions.map((s) => (
  <SubmissionCard
    key={s._id}
    submission={s}
    onClick={() => openDetail(s._id)}
    selected={checkedIds.has(s._id)}   // ← NEW
    onSelect={() => toggleCheck(s._id)} // ← NEW
  />
))}
```

**Style note:** Add a `btn-danger` CSS class to `theme.css` for the red delete button:
```css
.btn-danger {
  background: var(--error);
  color: #a33d3d;
}
.btn-danger:hover:not(:disabled) {
  background: color-mix(in srgb, var(--error) 80%, white);
  transform: translateY(-1px);
}
```

---

### 1.4 API Routes Doc Update

**File: `project architecture/API_ROUTES.md`** — add one row to the Submissions table:

```
| DELETE | `/api/submissions`  | yes   | delete multiple submissions by ids array in body |
```

---

## Feature 2 — Tutorial / Hello World Snippet

### 2.1 What Needs to Change (Analysis)

#### Current State
- `CodeEditor.jsx` exports a `LANGUAGES` array and renders a Monaco editor.
- `EditorPage.jsx` manages `code` state and passes `onCodeChange` down.
- When language is changed via `onLanguageChange`, the code in the editor is **not reset** — it keeps whatever the user typed.
- There is no concept of a "tutorial snippet" / placeholder code.

#### Desired Behaviour
1. When the user selects a language from the dropdown, a Hello World snippet for that language appears in the editor.
2. If the user presses **any key other than Tab**, the snippet disappears (editor becomes empty / user's cursor position takes over).
3. if user clickes on mouse then the code should remain on code editor so user car run it.
4. The snippet does **not** disappear on Tab (Tab in Monaco indents code — the tutorial should survive a Tab press so the user can explore indentation).

---

### 2.2 Frontend Plan

#### File: `frontend/src/components/editor/CodeEditor.jsx`

**Add a `HELLO_WORLD` map** (one entry per language in `LANGUAGES`):

```js
export const HELLO_WORLD = {
  c:          '#include <stdio.h>\nint main() {\n    printf("Hello, World!\\n");\n    return 0;\n}\n',
  cpp:        '#include <iostream>\nint main() {\n    std::cout << "Hello, World!" << std::endl;\n    return 0;\n}\n',
  java:       'public class Main {\n    public static void main(String[] args) {\n        System.out.println("Hello, World!");\n    }\n}\n',
  python:     'print("Hello, World!")\n',
  csharp:     'using System;\nclass Program {\n    static void Main() {\n        Console.WriteLine("Hello, World!");\n    }\n}\n',
  go:         'package main\nimport "fmt"\nfunc main() {\n    fmt.Println("Hello, World!")\n}\n',
  rust:       'fn main() {\n    println!("Hello, World!");\n}\n',
  swift:      'print("Hello, World!")\n',
  javascript: 'console.log("Hello, World!");\n',
  php:        '<?php\necho "Hello, World!";\n',
  kotlin:     'fun main() {\n    println("Hello, World!")\n}\n',
  ruby:       'puts "Hello, World!"\n',
  scala:      'object Main extends App {\n  println("Hello, World!")\n}\n',
};
```

**Add new props to `CodeEditor`:**
```js
const CodeEditor = ({
  language,
  onLanguageChange,
  code,
  onCodeChange,
  stdin, onStdinChange,
  onRun, running,
  isTutorial,        // ← NEW: true when current code is the tutorial snippet
  onDismissTutorial, // ← NEW: callback to clear tutorial state
}) => { ... }
```

**Monaco event wiring** (inside `handleEditorDidMount`):

```js
const handleEditorDidMount = (editor, monaco) => {
  // existing font-remeasure code stays
  if (document.fonts) {
    document.fonts.ready.then(() => monaco.editor.remeasureFonts());
  }

  // NEW: dismiss tutorial on mouse click into editor
  editor.onMouseDown(() => {
    if (isTutorial) onDismissTutorial();
  });

  // NEW: dismiss tutorial on any keydown EXCEPT Tab
  editor.onKeyDown((e) => {
    if (isTutorial && e.keyCode !== monaco.KeyCode.Tab) {
      onDismissTutorial();
    }
  });
};
```

> **Important:** `isTutorial` and `onDismissTutorial` must be captured via a ref inside `handleEditorDidMount` (because the closure captures the initial values). Use `useRef` for both inside `CodeEditor`:

```js
const isTutorialRef = useRef(isTutorial);
useEffect(() => { isTutorialRef.current = isTutorial; }, [isTutorial]);

const onDismissRef = useRef(onDismissTutorial);
useEffect(() => { onDismissRef.current = onDismissTutorial; }, [onDismissTutorial]);
```

Then use `isTutorialRef.current` / `onDismissRef.current` inside the event handlers.

**Visual cue:** While `isTutorial` is true, show a subtle overlay hint above the editor:
```jsx
{isTutorial && (
  <div style={{
    padding: "0.3rem 0.75rem",
    background: "color-mix(in srgb, var(--lavender) 50%, white)",
    fontSize: "0.75rem",
    color: "var(--text-muted)",
    borderBottom: "1px solid var(--border)",
    fontStyle: "italic",
  }}>
    Hello World snippet — click or type any key to dismiss
  </div>
)}
```

---

#### File: `frontend/src/pages/EditorPage.jsx`

**Add state:**
```js
const [isTutorial, setIsTutorial] = useState(false);
```

**Update `onLanguageChange` handler** (currently just calls `setLanguage`):
```js
const handleLanguageChange = (lang) => {
  setLanguage(lang);
  setCode(HELLO_WORLD[lang] ?? "");
  setIsTutorial(true);
};
```

**Import `HELLO_WORLD`:**
```js
import { HELLO_WORLD } from "../components/editor/CodeEditor";
```

**`onDismissTutorial` callback:**
```js
const dismissTutorial = () => {
  setIsTutorial(false);
  setCode("");  // clear the snippet — editor becomes a blank canvas
};
```

**Pass new props to `<CodeEditor>`:**
```jsx
<CodeEditor
  ...existing props...
  isTutorial={isTutorial}
  onDismissTutorial={dismissTutorial}
/>
```

**Edge case — initial load:**  
On first mount, `language` is `"python"` and `code` is `""`. Show the tutorial immediately:
```js
// In EditorPage — set initial state:
const [code, setCode] = useState(HELLO_WORLD["python"]);
const [isTutorial, setIsTutorial] = useState(true);
```

---

## Feature 3 — Judge0 Acknowledgement on Landing Page

### 3.1 What Needs to Change (Analysis)

#### Current State
- `LandingPage.jsx` renders a two-column layout: left side (developer info) + right sidebar (login/register panel).
- The left column uses a simple flex column — no fixed footer/overlay element.
- There is no credit or attribution for Judge0.

#### Desired Behaviour
- A small, non-intrusive badge/pill anchored to the **bottom-left corner** of the page (or the left panel) that says something like:  
  **"Powered by Judge0"** and links to [judge0.com](https://judge0.com).

---

### 3.2 Frontend Plan

#### File: `frontend/src/pages/LandingPage.jsx`

**Add a fixed/absolute badge element** at the bottom of the outer `<div>` (the full-viewport flex container):

```jsx
{/* Judge0 acknowledgement — bottom-left corner of the landing page */}
<a
  href="https://judge0.com"
  target="_blank"
  rel="noreferrer"
  style={{
    position: "fixed",
    bottom: "1rem",
    left: "1rem",
    display: "flex",
    alignItems: "center",
    gap: "0.4rem",
    padding: "0.35rem 0.75rem",
    borderRadius: "999px",
    background: "color-mix(in srgb, var(--lavender) 40%, white)",
    border: "1px solid var(--border)",
    fontSize: "0.72rem",
    color: "var(--text-muted)",
    textDecoration: "none",
    boxShadow: "var(--shadow)",
    transition: "opacity var(--ease)",
    opacity: 0.85,
  }}
  onMouseEnter={(e) => (e.currentTarget.style.opacity = "1")}
  onMouseLeave={(e) => (e.currentTarget.style.opacity = "0.85")}
>
  ⚡ Powered by Judge0
</a>
```

**Placement in JSX:** Add this just before the closing `</div>` of the root element — after the right sidebar `<div>`. Using `position: fixed` ensures it always stays at bottom-left regardless of scroll or panel height.

---

## Cross-Cutting Notes

### Files Touched — Summary

| File | Feature(s) | Type of Change |
|------|-----------|----------------|
| `backend/controllers/submission.controller.js` | 1 | Add `deleteMany` handler |
| `backend/routes/submission.routes.js` | 1 | Add `DELETE /` route |
| `frontend/src/api/submission.api.js` | 1 | Add `deleteSubmissions(ids)` |
| `frontend/src/components/history/SubmissionCard.jsx` | 1 | Add `selected` + `onSelect` props & checkbox |
| `frontend/src/pages/HistoryPage.jsx` | 1 | Add selection state, bulk-delete logic, UI controls |
| `frontend/src/styles/theme.css` | 1 | Add `.btn-danger` class |
| `frontend/src/components/editor/CodeEditor.jsx` | 2 | Add `HELLO_WORLD` map, `isTutorial`/`onDismissTutorial` props + Monaco event hooks + hint banner |
| `frontend/src/pages/EditorPage.jsx` | 2 | Add `isTutorial` state, `handleLanguageChange`, `dismissTutorial`, import `HELLO_WORLD` |
| `frontend/src/pages/LandingPage.jsx` | 3 | Add fixed Judge0 acknowledgement badge |

**Total: 9 files** — no new files need to be created.

---

### Dependencies & Risk Notes

> [!NOTE]
> **Feature 2 — Monaco event refs:** Monaco's `onMount` callback captures a stale closure. Using `useRef` to mirror the latest `isTutorial` and `onDismissTutorial` values is mandatory to avoid bugs where dismissal stops working after re-renders.

> [!WARNING]
> **Feature 1 — Bulk delete is irreversible.** Always require a `window.confirm` (or a modal) before sending the DELETE request. The server must enforce `student_id` ownership in the query to prevent cross-user deletion.

> [!TIP]
> **Feature 2 — Tab key code:** In Monaco's `KeyCode` enum, Tab is `monaco.KeyCode.Tab` (value `2`). Use the enum constant, not the raw number, to stay compatible across Monaco versions.

> [!IMPORTANT]
> **Feature 1 — `onCodeChange` is called by `dismissTutorial`:** After setting `code("")` in `EditorPage`, the parent's `code` state becomes `""` and gets passed back to Monaco via the `value` prop. Monaco is a controlled editor, so this works cleanly without needing to call any internal editor API.

---

### Implementation Order (Recommended)

1. **Feature 3** first — smallest, isolated, no backend needed, fastest to verify.
2. **Feature 2** next — frontend only, moderate complexity; test across all 13 languages.
3. **Feature 1** last — involves both backend and frontend; test edge cases (select all → delete, delete only visible item in detail pane, empty list state).

---

### Testing Checklist

#### Feature 1 — Bulk Delete
- [ ] Select one checkbox → "Delete Selected (1)" button enables
- [ ] "Select All" selects all visible submissions
- [ ] "Deselect All" clears all checkboxes
- [ ] Clicking a card body still opens the detail view (checkbox click is isolated)
- [ ] Confirm dialog appears before delete
- [ ] Cancelling confirm dialog leaves list unchanged
- [ ] Deleted items disappear from list immediately (optimistic update)
- [ ] If the currently-open detail submission was deleted, detail panel clears
- [ ] `DELETE /api/submissions` only deletes submissions belonging to the logged-in user
- [ ] Empty `ids` array is rejected by the backend with a 400 error

#### Feature 2 — Tutorial Snippet
- [ ] On page load (default: Python), Hello World snippet appears
- [ ] Snippet appears for every language in the dropdown
- [ ] Clicking inside Monaco editor clears the snippet
- [ ] Pressing any key other than Tab clears the snippet
- [ ] Pressing Tab inside the snippet **does not** clear it (just indents)
- [ ] After dismissal, typing works normally
- [ ] Switching languages again shows the new language's snippet

#### Feature 3 — Judge0 Badge
- [ ] Badge is visible in the bottom-left corner on the landing page
- [ ] Badge links to `https://judge0.com` in a new tab
- [ ] Badge does not interfere with the login/register form
- [ ] Badge is present only on the landing page (not on editor or history)
