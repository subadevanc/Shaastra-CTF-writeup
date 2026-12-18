#!/usr/bin/env bash
# Git World - flag is split across git history + a second branch + commit metadata.
set -e
unzip -q git_world.zip && cd gitquestion

echo "== branches =="
git branch -a

echo "== msg.txt through every commit (part 1 lives here) =="
for c in $(git rev-list --reverse --all); do
  printf '%s  ' "$(git log -1 --format='%h %s' "$c")"
  git show "$c:msg.txt" 2>/dev/null | tail -n1
done

echo "== part 2: odd author on the 'fourth commit' =="
git log --all --format='%h %an' | sort -u        # ster_!n sticks out

echo "== part 3: a second file that only exists on the side branch tip =="
git cat-file --batch-all-objects --batch-check | grep ' tree '   # find the fat tree
# then: git cat-file -p <that tree>  -> flag.txt ; git cat-file -p <flag.txt blob>

# Shaastra{m@  +  ster_!n  +  _g1t_commit}
# = Shaastra{m@ster_!n_g1t_commit}
