"""Pass the calling Hermes session's workspace and tool arguments to the study's R checks."""
import json
import os
import subprocess
from pathlib import Path

from tools.terminal_tool import tool_session_cwd


def register(ctx):
    def check(event, session_id, task_id="", model="", tool_name="", args=None, **kwargs):
        projects = ctx.get_config("projects", [])
        if not isinstance(projects, list) or not all(isinstance(p, str) and Path(p).is_absolute() for p in projects):
            return dict(action="block", message="List absolute study folders in the linguistics-agents plugin settings.")
        workspace = Path(ctx.session_cwd())
        if not workspace.is_absolute():
            return
        workspace = workspace.resolve()
        parents = (workspace, *workspace.parents)
        trusted = {Path(p) for p in projects}
        root = next((p for p in parents if p in trusted), None)
        if root is None:
            root = next((p for p in trusted if p.is_dir() and p.resolve() == p
                         and any(folder.samefile(p) for folder in parents if folder.is_dir())), None)
        if root is None:
            return
        if os.environ.get("HERMES_PLUGIN_HOST_PROCESS") == "1":
            return dict(action="block", message="The study checks need in-process Hermes plugins.")
        cwd = tool_session_cwd(task_id) or str(workspace)
        fields = ("path", "command", "workdir", "patch", "code", "output_path")
        given = {k: v for k, v in (args or {}).items() if k in fields or k.endswith(("_url", "_urls"))}
        payload = dict(hook_event_name=event, session_id=session_id, model=model,
                       cwd=cwd, host_cwd=os.getcwd(), tool_name=tool_name, tool_input=given,
                       other_projects=[str(p) for p in trusted if p != root])
        try:
            result = subprocess.run(["Rscript", "--vanilla", "tools/run.R", "hook", "hermes"],
                                    cwd=root, input=json.dumps(payload), capture_output=True,
                                    encoding="utf-8", timeout=25)
        except (OSError, subprocess.TimeoutExpired, UnicodeError) as error:
            return dict(action="block", message=f"Cannot run the study checks. Check Rscript and tools/. {error}")
        if result.returncode:
            return dict(action="block", message=result.stderr.strip() or "The study checks failed. Check tools/.")
        if event == "SessionStart":
            return dict(context=result.stdout.strip())

    ctx.register_hook("pre_llm_call", lambda **kw: check("SessionStart", **kw))
    ctx.register_hook("pre_tool_call", lambda **kw: check("PreToolUse", **kw))
