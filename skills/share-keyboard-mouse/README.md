# share-keyboard-mouse

One keyboard and mouse across two or more nearby computers, using [Deskflow](https://github.com/deskflow/deskflow), a free software KVM for Linux, Windows and macOS.

Deskflow does the actual work. This skill is a guide that lets an assistant configure it with you, including the problems we ran into while doing it.

Once installed, ask Claude Code something like "use this keyboard and mouse on the laptop next to me".

## What has been tested

| Server | Client | Status |
|---|---|---|
| Linux (GNOME 46, Wayland) | Windows | Tested with Deskflow 1.27.0 |
| Any other combination | | Based on Deskflow's documentation and source code, not tested |

Reports and fixes for the other combinations are welcome in the issues.

## Safety

The skill keeps TLS and fingerprint checks on and is meant for a trusted local network. Read [SKILL.md](SKILL.md) before letting an assistant follow it.
