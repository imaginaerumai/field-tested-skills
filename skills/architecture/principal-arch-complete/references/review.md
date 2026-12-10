# Review checklist

## Architecture

Review the whole flow, not only the box labels: entry point, authentication, request handling, storage, background work, and every external call.

- Each element has the right C4 type. A C4 container is a runtime app or data store, not necessarily a Docker container.
- A store owned by the system sits inside the system boundary even when a managed service hosts it. Show the hosting in the deployment view.
- Capability boxes in a business view do not invent services.
- A dependency drawn as solid matches evidence. An installed library is not a persistence path. An environment variable is not proof of a runtime call.
- In a target view, separate chosen designs from open options, and give dashed lines one meaning in the legend.
- Authentication flows go through the component that does the work, such as a gateway or adapter. Do not draw a direct token exchange the code does not perform.
- Arrow labels follow the arrow's direction: `Requests prices · HTTPS`, not `Responses` on a request arrow. Each arrow has one purpose.
- Network appliances such as proxies and firewalls sit on the path they guard, and nowhere else.
- A resource group is not a network. An endpoint is not the service behind it. Do not infer private connectivity from old screenshots.

## Visual

Inspect the final PNGs at full canvas size, plus the XML geometry. Reference checks alone cannot prove a diagram looks right.

Failure modes seen in real diagrams:

1. Large invisible icon groups left arrowheads floating over 100 px from the visible icon. Fix: a visible outline with matching group bounds and explicit ports.
2. An arrow ended at x 1015 while its target was centered at x 800. Fix: check that each endpoint lies on the visible target outline.
3. Two branch labels overwrote each other. Fix: separate tracks for independent routes, with labels above clear horizontal legs.
4. White label backgrounds erased other lines, node borders, and boundaries. Fix: move the label. That is cheaper than adding routes.
5. Two dependencies briefly shared a corridor and looked joined. Fix: route them apart so crossings and junctions are distinct.
6. A diagonal in one export differed from the orthogonal route in the editor. Fix: explicit waypoints, used by every export.
7. Relative edge labels in diagrams.net anchor at half the path length. One sat off the page. Fix: empty edge values and absolute label cells.
8. A node overlapped a boundary title after a route change. Fix: reserve a title strip and keep nested nodes below it.
9. Short nodes shrank icons until they were unreadable. Fix: raise the node height or simplify the content.
10. Moving one footer label pushed its background onto the boundary border. Fix: re-render after every layout change.

Final checks:

- No geometry off the page and no cropped text.
- Every source, target, and parent id resolves.
- Arrow endpoints sit on visible outlines.
- No label covers an unrelated line or border.
- Boundary titles are visible.
- The `.drawio` and the PNGs show the same architecture and routes.

If native diagrams.net export was not inspected, say so.

## Independent review

When the user asks for independent review, split it three ways: architecture against the code, C4 conventions, and visual connectors. Reviewers report evidence and the smallest correction. The owner fixes, re-renders, and re-reviews the views that changed. If no independent reviewer ran, do not imply that one did.

## Sources

- C4 model: [system context](https://c4model.com/diagrams/system-context), [container](https://c4model.com/diagrams/container), [component](https://c4model.com/diagrams/component), [notation](https://c4model.com/diagrams/notation), [checklist](https://c4model.com/diagrams/checklist).
- Microsoft: [architecture design diagrams](https://learn.microsoft.com/en-us/azure/well-architected/architect-role/design-diagrams), [Azure icons and terms](https://learn.microsoft.com/en-us/azure/architecture/icons/).
