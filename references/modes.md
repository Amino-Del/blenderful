# Working modes

The user chooses. Don't switch mode without asking. The judging team is a separate choice, and any size works with any mode.

## Rules whenever subagents build

- **One agent owns the live Blender.** The MCP drives a single scene, and two agents in it overwrite each other. The lead (you) owns it. Others work in background Blender on their own copy and save their own part file.
- **Own names.** Each agent uses its own collection and a prefix for objects and materials. Reused names have changed scenes silently during merging.
- **One agent merges**, then renders and looks again.
- **One heavy render at a time.** All agents share one graphics card, so builders make only small stills.
- **Check the work, not the report.** Open the part file and look before accepting it.
- **Effort by role.** If the Agent tool allows it, give sizing and reviews high effort and builders medium, and keep everyone on the lead's model. Details and the fallback are in [fast-workflow.md](fast-workflow.md).

## Full team (max mode)

Highest usage. Follow [full-team.md](full-team.md). Separate pieces are built in parallel, and other agents review each piece and the joined model.

## Lead with helpers

Medium usage. You plan, build and join. Use a subagent when a piece is separate and would crowd the main work: research, transcribing dense text, one self-contained part, the matched-view review, or a fresh look at a problem you have failed to fix twice. Do short or closely connected work yourself.

## Solo

Lowest usage. No subagents, except the judging team if the user chose one. The matched-view review is then your own second pass, so don't call it independent. Follow the same stages in order. Finish comparing one side with its references before starting the next, and keep the fault list in `job.md`. If the object is too much for this mode, say so and offer to switch.
