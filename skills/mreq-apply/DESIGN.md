# Design rules

Two rules hold for all the code you write for an mreq task document. `SKILL.md` and `IMPLEMENTER.md` send you here; the sections on when to stop are in the file that sent you.

- **Don't overdesign.** Write what the task needs, and nothing more. Add no option, setting, layer or abstraction that no task and no decision asks for. When the code needs a long explanation, it is too complex: make it smaller.
- **Don't reinvent the wheel.** Before you write new code, look for what already does the job, in this order: what the task names, the project's own code, a dependency the project already has, the standard library or the platform. Use what you find. A dependency the document does not name is work outside its scope: stop before you add it.
