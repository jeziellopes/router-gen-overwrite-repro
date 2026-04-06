# Reproduction: TanStack Router Generator Overwrites Route File

Minimal reproduction for a bug in `@tanstack/router-generator` where a non-atomic write
(truncate-then-fill) causes the generator to silently overwrite an existing route file
with a boilerplate stub.

**Affects:** `@tanstack/router-plugin` `^1.167.x`, `@tanstack/router-generator` `^1.166.x`

---

## Setup

```sh
pnpm install
```

## Reproduce the Bug

**Terminal 1** — start the dev server (Vite watcher must be active):

```sh
pnpm dev
```

**Terminal 2** — trigger the non-atomic write:

```sh
python3 reproduce.py
```

Then check `src/routes/index.tsx`:

```sh
cat src/routes/index.tsx
```

**Expected:** the file contains `UPDATED: Welcome Home — Bug Reproduction!`  
**Actual (bug):** the file is replaced with a boilerplate stub:

```tsx
import { createFileRoute } from '@tanstack/react-router'

export const Route = createFileRoute('/')({
  component: RouteComponent,
})

function RouteComponent() {
  return <div>Hello "/"!</div>
}
```

No warning is printed. The original content is permanently lost.

---

## Why It Happens

`open('w')` in Python (and most write tools) truncates the file to zero bytes before
writing new content. The Vite watcher fires on the transient empty state. The generator
reads the empty file and unconditionally scaffolds it — a branch intended only for
truly new (never-seen) files.

The fix: guard the scaffolding branch with a check on the previous cache entry.

---

## Original Example

This repo is based on the
[quickstart-file-based](https://github.com/TanStack/router/tree/main/examples/react/quickstart-file-based)
example from TanStack Router.
