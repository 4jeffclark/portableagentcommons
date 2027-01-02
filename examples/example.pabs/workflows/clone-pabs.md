# Workflow — clone-pabs

Copy an archetype persona into a workspace.

## Steps

1. Run `skills/load-standard`.
2. Ask for the archetype persona and the destination workspace.
3. Copy the whole archetype folder into the workspace `Personas/` folder. A clone is a full copy.
4. Set `lineage` to the single parent: `{"name": ..., "location": ...}`. Replace any lineage the copy had.
5. `name` is the parent persona's manifest name. `location` is the parent folder location.
6. Do not record more than one parent. `lineage` records where this copy came from.
7. Run `skills/validate` on what this workflow produced. Report errors and warnings.
