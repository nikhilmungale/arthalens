# Step 8 — Build the dashboard

**Goal:** one HTML file the user can download, open offline in any browser, and keep.

1. Collect the canonical numbers from `outputs/index.md` and the step outputs.
2. Build one HTML file following the specification in `computations.md` (section 5).
3. The file embeds all data and code. It loads nothing from the internet and sends nothing anywhere.
4. Sections: headline figures · monthly money in vs spending · spending mix · asset allocation and holdings · advisor-recommendation verdicts · health scorecard · stress scenarios · opportunities and action plan · disclaimer.
5. Mask identifiers. Put the dashboard where `outputs.destination` says. Create a shareable page only if `sharing.mode` allows it.

Check the file opens and that its headline figures match `outputs/index.md` before handing it over.
