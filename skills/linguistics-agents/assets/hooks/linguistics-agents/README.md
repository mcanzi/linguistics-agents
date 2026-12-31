# Project checks for Hermes Agent

Use a local workspace with in-process plugins. Hermes 1.1.2 runs the plugin from your profile.
The researcher must review it and each study’s `tools/` before enabling it. Both run with your permissions.

1. Copy the skill folder into the active profile’s `skills/` folder (normally `~/.hermes/skills/`).
   Check `hermes skills list`.
2. From the skill, copy the folder `assets/hooks/linguistics-agents` into the profile’s `plugins/`
   folder. Keep any existing copy aside. Run `hermes plugins enable linguistics-agents`.
3. In the profile’s `config.yaml`, merge the following settings into the existing `plugins` section.
   Keep the enabled list and other entries. Replace the example with the full path printed by setup.
   List only trusted study roots, one per line. On Windows use forward slashes.

```yaml
plugins:
  entries:
    linguistics-agents:
      settings:
        projects:
          - "/home/researcher/My study"
```

Check `hermes plugins show linguistics-agents`. Restart the gateway (`hermes gateway restart` for
a service) and reopen the app or CLI. Select the study as the desktop workspace or launch the CLI
from that folder. Starting elsewhere and typing `cd` later cannot activate the plugin.
Use a separate workspace for each study. Checks cover the active study. Commands that reach into
another folder can escape them. Only the agent may see the startup message.

Verify activation in a new session. Check for its ID in `ai_usage.csv` after the first message.
Try the disposable study test in the skill’s `references/setup.md`. A plugin listed as enabled can
still be missing from a running session.

Repeat the copy and restart after updates. Remove a study from the list when you move it or stop
using it. To stop all checks in Hermes run `hermes plugins disable linguistics-agents` and restart.
