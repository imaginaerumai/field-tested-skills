# Style and XML conventions

## Visual defaults

| Element | Value |
|---|---|
| Canvas | 1800 x 1100, white, landscape, grid 10 |
| Margins | About 50. Footer note near y 1000, legend near y 1065. |
| Title | Arial or Helvetica, centered, 28 px, bold |
| Subtitle | 15 px, centered, grey. State the scope and the review date. |
| Node title | 20 px bold, centered under the icon |
| Node description | 16 px, centered, `#444`, one line |
| Icon | Up to 80 x 80. Raise the node height before shrinking an icon. |
| Owned node | Fill `#EDF3FB`, thin `#7D96BD` outline, radius about 5 |
| External node | White fill, same outline |
| System boundary | Fill `#E0ECFA`, thin `#7D8792` outline, radius about 24, title 20 px bold top left |
| Nested boundary | White. Dashed 7/5 when proposed. |
| Connector | `#555`, 1 px, one small filled arrowhead, explicit orthogonal route |
| Relationship label | 15 px, white background. A verb or purpose, then the protocol where verified: `Reads, writes · SQL`. |
| Proposed edge | Dashed 6/4, explained in the legend |

Prefer parallel rows and columns with clear horizontal channels. Colors show scope, not health or confidence. Give each line style one meaning, for example solid for what exists and dashed for an open decision. Keep caveats in the footer, not in node text.

## diagrams.net XML

Use uncompressed `<mxfile><diagram id="..."><mxGraphModel pageWidth="1800" pageHeight="1100"><root>` with base cells `0` and `1`. `drawio_kit.py` writes exactly this subset.

- Each node is a visible background rectangle plus a `group` with the same absolute geometry. The icon, title, and description sit inside the group with relative geometry.
- Edges reference the group, whose bounds match the visible outline. An 80 px icon inside an invisible 400 px group makes arrows look as if they float.
- Icons are embedded as `shape=image;image=data:image/svg+xml,<percent-encoded SVG>;`. Encode with `urllib.parse.quote(svg, safe='')`, so raw semicolons cannot break the style string.
- Edges use `edgeStyle=none`, explicit `exitX/exitY` and `entryX/entryY`, and `exitPerimeter=0` and `entryPerimeter=0`. Port fractions are `(endpointX - nodeX) / nodeWidth` and `(endpointY - nodeY) / nodeHeight`, within 0 and 1.
- Route bends live in `<mxGeometry relative="1"><Array as="points">`.
- An edge's `value` stays empty. Its label is a separate text cell with absolute geometry. diagrams.net anchors edge labels at half the path length, which put labels off the page in past diagrams.
- Layer order: boundaries, connectors, node backgrounds, icons and text, then label backgrounds.
- A resource group, a network, and a software system are different scopes. Draw them as separate rectangles with separate titles.

## Export limits

`export_drawio.py` supports embedded SVG images, rounded rectangles, plain text, groups with relative child geometry, explicit port and waypoint edges, dashed lines, and independent labels. It rejects compressed diagrams, linked or non-SVG media, automatically routed edges, and edge labels. For richer native shapes, export with diagrams.net itself and say so. Typography can differ slightly from native diagrams.net.
