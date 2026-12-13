#!/usr/bin/env bash
# Run when you leave a shared PC, AFTER the submission was sent and after /logout in Claude Code. Asks before deleting.
cd "$HOME" || exit 1
L=(mdkit .claude .claude.json .local/bin/claude .local/share/claude .local/state/claude .cache/claude .cache/claude-cli-nodejs)
echo "Will delete from $HOME (only what exists):"; for f in "${L[@]}"; do [ -e "$f" ] || [ -L "$f" ] && echo "  $f"; done
echo "and the mdkit lines in ~/.bashrc. Anything you saved inside ~/mdkit goes too."
echo "Not deleted: ~/run_gmx, ~/run_lmp, ~/name-ID and its zip. Remove those yourself."
echo "If Claude Code was on this PC before you, answer no and delete only ~/mdkit by hand."
read -r -p "Submission sent, and delete all this? Type yes: " a </dev/tty || exit 1
[ "$a" = yes ] || { echo "nothing deleted"; exit 0; }
[ -f .bashrc ] && sed -i -e '/^# mdkit PATH$/,/micromamba shell hook -s bash/d' -e '/^export HWLOC_COMPONENTS=-gl  # mdkit/d' .bashrc
rm -rf -- "${L[@]}"
echo "done. Now the browser: sign out of claude.ai, Google and email, clear the browsing data, check saved passwords."
