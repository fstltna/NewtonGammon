# NewtonGammon changelog

The version is set in `NewtonGammon.ns` (`kBgVersion`) and shown in the About slip.
When you build a release, set the same number in NTK's Project Settings.

## 1.0.6 (2026-12-28)

- Turning the screen: the app now lays itself out just after the rotation
  instead of during it, because 1.0.5 could lock up in Einstein, even offline.
  The same fix was confirmed there in NewtonHotline 1.0.3.

## 1.0.5 (2026-12-28)

- Turning the screen no longer closes and reopens the app, which ended the
  connection and could hang. The match, a move half made, the messages and any
  open slip all stay. The same fix was confirmed in NewtonHotline.

## 1.0.4 (2026-12-25)

- The last line of the message list is no longer cut off.
- The player list shortens experience (1406870 shows as 1.4M) so names fit.
- Confirmed on fibs.com from Einstein: login, player list, starting a match
  with a bot, and the bot's moves.

## 1.0.3 (2026-12-25)

- Fixed the app opening without its background and buttons: it no longer
  changes its views while opening, and redraws itself in full right after.

## 1.0.2 (2026-12-25)

- Fixed error -48200 on connecting (package built with tntk only): callbacks
  couldn't see their enclosing function's variables. The compiler patch now
  handles this, and the package tests store variables the way a Newton does.
- The app paints its own background, so the Notepad doesn't show at the edges.

## 1.0.1 (2026-12-25)

- Ready-to-install package, `NewtonGammon.pkg`, built without NTK. The build
  script and the compiler fixes it needs are in `pkg/`.

## 1.0.0 (2026-12-25)

- First version: log in to FIBS, invite and be invited, play and resume matches,
  double, resign, and exchange private messages.
