"""
Reproduction script for TanStack Router generator overwrite bug.

The generator scaffolds route files when it reads an empty file.
A non-atomic write (truncate-then-fill) briefly leaves the file empty,
triggering the generator to overwrite the file with a boilerplate stub.

Usage:
  1. Start the dev server in a separate terminal: pnpm dev
  2. Run this script:                             python3 reproduce.py
  3. Check src/routes/index.tsx — it will be replaced with a stub.
"""

import time

TARGET = "src/routes/index.tsx"

NEW_CONTENT = """\
import { createFileRoute } from '@tanstack/react-router'
import * as React from 'react'

export const Route = createFileRoute('/')({
  component: HomeComponent,
})

function HomeComponent() {
  return (
    <div className="p-2">
      <h3>UPDATED: Welcome Home — Bug Reproduction!</h3>
    </div>
  )
}
"""

print(f"Writing to {TARGET} using a non-atomic write (truncate-then-fill)...")

# open('w') truncates the file to zero bytes first, THEN writes.
# The Vite watcher fires on the transient empty state before the write completes.
with open(TARGET, "w") as f:
    time.sleep(0.05)  # give the watcher time to observe the empty file
    f.write(NEW_CONTENT)

print("Write complete.")
print(f"\nCheck {TARGET} — if the bug is present, it will contain a boilerplate stub.")
print("Expected: your updated content with 'UPDATED: Welcome Home'")
print("Actual:   'function RouteComponent() { return <div>Hello \"/\"!</div> }'")
