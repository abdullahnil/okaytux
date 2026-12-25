# SkyTux, as included in OkayTux

[SkyTux](https://github.com/Yusuf-Yonturk/skytux) is by **Yusuf Yontürk** and its contributors, under the GNU General
Public License, version 3 or later. The licence is in [LICENSE](LICENSE).

This is **not** the original. It is commit `760163b` of SkyTux, changed on 2026-12-25 by abdullahnil. Please report
problems with it to OkayTux, not to SkyTux.

What was changed, line by line in [changes.patch](changes.patch):

- The invisible layers of other GNOME extensions no longer make windows black in the pictures.
  Offered to SkyTux: [#5](https://github.com/Yusuf-Yonturk/skytux/pull/5)
- The first click is not lost on GNOME without a mouse.
  Offered to SkyTux: [#6](https://github.com/Yusuf-Yonturk/skytux/pull/6)
- "All ordinary applications" does not include terminals, code editors, file managers and system settings. Each of
  those is still asked about. The assistant also cannot use the window it runs in.
- It cannot use OkayTux's own window either, because applications can be allowed there.

SkyTux's tests, documentation and history are in its own repository.
