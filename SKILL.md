---
name: share-keyboard-mouse
description: Set up, start or fix one keyboard and mouse shared across two or more nearby computers over the local network with Deskflow, a free software KVM for Linux, Windows and macOS in any combination. Use when someone wants to control the laptop or PC next to them with the same keyboard and mouse, asks for a software KVM or an alternative to Synergy, Barrier or Input Leap, wants to start an existing Deskflow setup again, or has Deskflow failing to connect, reconnecting in a loop, crashing, or not letting the pointer cross screens. Also for Italian requests such as "usa la stessa tastiera sull'altro PC" or "avvia tutto su entrambi i computer".
---

# One keyboard and mouse, several computers

Push the pointer past the edge of one screen and it appears on the next computer. The keyboard follows the pointer. Each computer keeps its own display: [Deskflow](https://github.com/deskflow/deskflow) shares input, not video.

- **Server**: the computer the keyboard and mouse are physically connected to.
- **Client**: every other computer you want to control.

**What has been tested:** Linux server (GNOME 46, Wayland) with a Windows client, on Deskflow 1.27.0. Everything else here comes from Deskflow's documentation and source code. Tell the user when their combination is one of the untested ones.

## Rules

- You can only act on the computer this session runs on. For the other one, use the handoff prompt in step 5.
- Ask before installing software, changing a firewall, or logging the user out.
- Keep TLS and fingerprint checks on, even where a guide suggests turning them off to fix a connection.
- The user compares and accepts fingerprints. Add one yourself only if they explicitly ask, and only the exact value reported by the other computer.
- Use Deskflow on a trusted local network. Never expose its port to the internet.
- Enable start at login only if the user asks for it.
- Don't say it works until the user has moved the pointer across and back.

## Already set up? Just start it

If Deskflow is installed and configured, change nothing:

1. Start Deskflow on the server, press **Start** if it isn't running, and check that it is listening (step 4).
2. Start Deskflow on the client. If you can't reach that computer, give the user this prompt for a session running there:

   ```text
   Start the Deskflow client that is already configured on this computer, check that it connects to [SERVER_IP]:24800 and tell me the result. Don't change its configuration.
   ```

3. If the server's IP address has changed, update it on the client.
4. Do the test in step 7.

## 1. Find out what you're working with

Work out what you can, then ask for the rest in one message:

1. Which computer are the keyboard and mouse connected to?
2. Which operating system does each computer run?
3. Are they on the same network?
4. Facing the server's screen, is the client to the left, right, above or below?

A photo or short video of the desk can answer most of this. Confirm anything that isn't clear.

## 2. Install the same version on each computer

| System | Requires | Install |
|---|---|---|
| Linux | a recent distribution, or Flatpak | `flatpak install --user flathub org.deskflow.deskflow` |
| Windows | Windows 10 1809 or later | `winget install --id Deskflow.Deskflow -e` |
| macOS | macOS 13 (Apple silicon) or 12 (Intel) | `brew tap deskflow/tap`, then `brew install deskflow` |

Otherwise, download it only from the [official releases](https://github.com/deskflow/deskflow/releases).

## 3. Prepare each system

### Linux

```bash
echo "$XDG_SESSION_TYPE / $XDG_CURRENT_DESKTOP"
```

On X11, go to step 4. On Wayland, Deskflow needs a desktop portal: `InputCapture` for a server, `RemoteDesktop` for a client.

```bash
gdbus introspect --session --dest org.freedesktop.portal.Desktop \
  --object-path /org/freedesktop/portal/desktop \
  | grep -E 'portal\.(InputCapture|RemoteDesktop)'
```

If the one you need is missing:

- **GNOME 46+**: install `xdg-desktop-portal-gnome`.
- **KDE Plasma 6.1+**: install `xdg-desktop-portal-kde`.
- **Other desktops**: support may not exist yet. Use an X11 session if there is one, and check the [Wayland status page](https://github.com/deskflow/deskflow/discussions/7499).

Logging out may not be necessary. On GNOME, try this first and repeat the check:

```bash
systemctl --user restart xdg-desktop-portal-gnome.service xdg-desktop-portal.service
```

Clipboard sharing on Wayland needs GNOME 50+ or Plasma 6.7.1+. On older versions the keyboard and mouse still work, but copy and paste between computers doesn't.

### Windows

- The installer adds the firewall rules. The portable version doesn't.
- The background service lets Deskflow work with administrator (UAC) prompts and the login screen. Keep it on for a client. If a Windows **server** misbehaves, try turning the service off in the settings.

### macOS

The user has to grant these in **System Settings > Privacy & Security**:

- **Accessibility**: allow both the `Deskflow` app and the `deskflow` process.
- **Input Monitoring**: also needed when the Mac is the server, or keystrokes won't reach the clients.
- **Local Network**: allow it if macOS asks (macOS 15 and later).

After an update, remove the old Deskflow entries from these lists and add them again.

The app isn't signed with an Apple certificate, so macOS may call it "damaged". If it came from an official source and the user agrees, clear the quarantine flag:

```bash
xattr -c /Applications/Deskflow.app
```

## 4. Set up the server

1. Open Deskflow and choose **Use this computer's keyboard and mouse**.
2. Press **Start** and note the server's local IP address.
3. Check that it is listening on TCP port 24800:

   | System | Command |
   |---|---|
   | Linux | `ss -ltn \| grep 24800` |
   | Windows (PowerShell) | `Get-NetTCPConnection -LocalPort 24800 -State Listen` |
   | macOS | `lsof -nP -iTCP:24800 -sTCP:LISTEN` |

4. If a firewall blocks it, allow the port from the local network only. With `ufw`, using your own subnet: `sudo ufw allow from 192.168.1.0/24 to any port 24800 proto tcp`.
5. Add the client in **Configure Server**, in its real position. Its name must match the one Deskflow shows on the client exactly. If an unknown client connects first, Deskflow offers to add it.

**Use the app for the screen layout, not the settings file.** Each screen also needs a complete `[computer_NAME]` section, and Deskflow 1.27.0 crashes at launch without it. If that has happened, restore the previous file.

## 5. Set up the client

On the client, choose **Use another computer's mouse and keyboard**, enter the server's IP address and press **Start**.

If the user can open an assistant on that computer, fill in the brackets and give them this:

```text
Set up this computer as a Deskflow CLIENT, so I can control it with the keyboard and mouse of another computer on the same network.

- Server: [SERVER_IP], port 24800, Deskflow [VERSION].
- Install that same version from an official source: winget (Deskflow.Deskflow), Flathub (org.deskflow.deskflow), the deskflow/tap Homebrew tap, or https://github.com/deskflow/deskflow/releases. Ask me before downloading.
- Use client mode with that IP address and keep TLS on. Don't enable start at login unless I ask.
- Tell me this computer's exact name in Deskflow and its SHA-256 fingerprint. The server needs both.
- When the server's fingerprint appears, stop and let me compare it with this one: [SERVER_FINGERPRINT]
- If it can't connect or keeps reconnecting, show me the last lines of the log. Don't turn off TLS or the firewall.
- On macOS, tell me which permissions to grant in System Settings.
```

## 6. Approve both fingerprints

The check goes both ways, so there are **two** approvals:

1. On the client, the user accepts the server's fingerprint.
2. On the server, the user accepts the client's fingerprint, in a window called **New client connecting**.

These are certificate codes, not anyone's actual fingerprints. Accept only if the whole code matches. The window may be hidden behind others.

On Wayland, the desktop may also ask for permission to capture the keyboard and mouse. The pointer can't cross until the user allows it.

## 7. Test it with the user

- [ ] The pointer crosses at the middle of the edge, not the corner, and comes back.
- [ ] Typing goes to the computer the pointer is on.
- [ ] Accented letters, symbols such as `@`, and shortcuts are right.
- [ ] Copy and paste works, where supported.

Between a Mac and a PC, shortcuts can feel wrong because Command acts as the Windows/Super key. Remap the modifier keys for that computer in the server's settings.

Keep the client's own keyboard or trackpad within reach in case the connection drops.

## Troubleshooting

| Symptom | Check |
|---|---|
| The client times out | Server is listening, IP address is right, same network, firewall. Guest Wi-Fi often isolates devices. |
| It reconnects every second, with no error | The server hasn't approved the client's fingerprint (step 6). |
| The server rejects the client | The screen name doesn't match the client's name. |
| Connected, but the pointer won't cross | Screen position, Scroll Lock (it locks the pointer to one computer), and the Wayland or macOS permission. |
| Clicks work on a Mac server's clients, but typing doesn't | Input Monitoring on the Mac. |
| Worked before, not now | The server's IP address changed. Reserve it in the router. After updating Deskflow on a Mac, grant the permissions again. |
| Wrong characters | Use the same keyboard layout on both computers. |

For anything else, set the log level to **Debug** and reproduce the problem. On a Wayland server, `setting up input capture session` should be followed by `portal input capture session initialized` and `enabling the portal input capture session`. If it stops before that, the permission request is still waiting or the portal isn't responding. Set the log back to **Info** when you're done.
