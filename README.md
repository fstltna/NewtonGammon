# NewtonGammon

Version 1.0.6. See [CHANGELOG.md](CHANGELOG.md) for what changed in each version.

A client for [FIBS](http://www.fibs.com), the First Internet Backgammon Server, for the MessagePad 2000/2100 (Newton OS 2.1). It's built the same way as NewtonGo and connects through Newton Internet Enabler.

- Graphical board with tap-to-move, undo before sending, pip counts and the doubling cube
- Invite players from a list or by name, accept invitations, resume saved matches
- Double, accept, reject and resign (single game, gammon or backgammon)
- Private messages
- Works upright and sideways, and stays connected when you turn the screen

![Two screens from the test simulator](screenshots.png)

## Files

| File | What it is |
|---|---|
| `NewtonGammon.pkg` | The ready-to-install package |
| `NewtonGammon.f` | The whole program as one NTK text file, with Mac (CR) line endings |
| `NewtonGammon.ns` | The same source with Unix line endings, for reading or for git |
| `icon/` | Extras icon: Mac resource file for NTK, plus PICT and PNG |
| `pkg/` | Script and compiler patch for building the package without NTK |
| `tests/` | A simulated Newton and FIBS sessions to test against (Python 3 with Pillow) |

After changing `NewtonGammon.ns`, make the NTK copy again:

    tr '\n' '\r' < NewtonGammon.ns > NewtonGammon.f

## Installing

Install `NewtonGammon.pkg` like any other package, in Einstein or on the 2100. It appears in Extras as **Backgammon**.

## Building with NTK 1.6.4

1. In NTK, choose **File > New Project**, then open **Project > Settings**:
   - Application Name: `Backgammon`
   - Application Symbol: `NewtonGammon:fstltna`
   - Platform: `Newton 2.1`
2. Add `NewtonGammon.f` to the project.
3. Choose **File > New Layout**, draw one plain **clView** of any size, save it as `NewtonGammon.lyt`, add it to the project and mark it as the main layout.
4. Make sure `NewtonGammon.f` is **above** `NewtonGammon.lyt` in the project window (**Project > Process Earlier**).
5. Give the clView an **afterScript** slot with this one line:

   ```
   foreach slot, val in kBgBase do thisView.(slot) := val;
   ```

6. For the icon, copy `icon/NewtonGammon Icons` into your BasiliskII shared folder together with its `.rsrc` and `.finf` entries. Add it to the project and pick "NewtonGammon icon" in Project Settings (and "NewtonGammon icon!" for the mask).
7. Choose **Project > Build Package** and download it.

If NTK reports an undefined constant, the fixes in NewtonGo's README apply here too.

## Building without NTK

The included package was made with [tntk](https://github.com/ekoeppen/tntk) on Linux. You need CMake, a C++ compiler, flex, bison and Python 3 with Pillow.

    git clone https://github.com/ekoeppen/tntk && cd tntk
    cmake -S . -B build -DUSE_DCL=OFF
    patch -p1 -d build/_deps/newt0-src < ../NewtonGammon/pkg/newt0-fixes.patch
    cmake --build build
    cd ../NewtonGammon
    python3 pkg/build.py ../tntk/build/tntk ../tntk/examples/native

The patch matters. Unpatched, the compiler gets two things wrong that show up only on a Newton:

- Functions that end in an `if` with no `else` return without a value. `build.py` checks for this and won't save a package that has it.
- Nested functions can't see the variables of the function around them, which gave error -48200 on connecting in 1.0.1. `python3 tests/test_fibs.py -p` catches this.

## Getting a FIBS account

The program can't create an account. From any computer, run `telnet fibs.com 4321`, log in as `guest` and follow the prompts to pick a name and password.

## Playing

1. Tap **Connect**, enter your FIBS name and password, and tap **Connect**. The password shows as you type, is sent unencrypted (FIBS has no other way), and is never saved.
2. Tap **Players** to see who's ready to play, strongest first, with rating and experience. Pick a player, then a match length. **By name...** invites someone who isn't listed; choose **Resume saved match** to carry on an interrupted match.
3. Or tap **Get ready** so others can invite you.

You always play black, moving toward the tray at the lower right, whichever way FIBS has you moving.

- **Roll** and **Double** appear when it's your turn.
- Tap a checker. Boxes show where it can go, including places that use both dice. Tap one to move there. Tap the checker twice to use the larger die.
- **Undo** takes back one step. When you've moved as many checkers as FIBS asks for, **Send** appears; nothing is final until you tap it.
- A dot marks the checkers your opponent just moved.
- The cube sits in the tray, nearer its owner.
- FIBS checks every move. If it refuses one, its message appears and you can undo and try again.

Logging off or losing the connection during a match leaves it saved on FIBS.

## What the program changes in your FIBS settings

When you log in it sets `boardstyle 3`, turns `autoboard`, `moreboards`, `double` and `notify` on and `bell` off, and marks you as back if you were away. FIBS remembers these, so other clients will see them too.

## What's been tested

The source has been run in a simulated Newton (`python3 tests/test_fibs.py`) against scripted FIBS sessions written from the published [client protocol](https://fibscompanion.sourceforge.net/fibs_interface.html): login and refused login, invitations both ways, whole games in all four side and direction combinations, doubling, resigning, match end, dropped connections, resuming, and random positions against a separate statement of the movement rules.

The same tests also run on the compiled package (`python3 tests/test_fibs.py -p`), executing its bytecode, and give the same screens.

On the live fibs.com server, from Einstein: login, the player list, inviting a bot, starting a match and the bot's moves all work.

**Not tested yet:** a real Newton, building in NTK, turning the screen during a match (the same change works in NewtonHotline, in Einstein), and on the live server: finishing a match, doubling, resigning and resuming.
