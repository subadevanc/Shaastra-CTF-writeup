# Git World - Shaastra CTF Prelims Round 2

*Challenge prompt: [question.md](question.md) - [screenshot](question.jpg)*


**Category:** osint (really a git-forensics one)
**Points:** ~51 (40 solves)
**Flag:** `Shaastra{m@ster_!n_g1t_commit}`

## The challenge

> Can you navigate the twists and turns of the file and find the flag?
>
> Download the attached repository and dig through its history. `git log` shows
> more commits than the latest file content lets on - and there's more than one
> branch.

So we get a zipped repo and the prompt basically tells us the plan: the working
tree is a decoy, the goodies are in history, and don't forget the branches.

## First look

Unzip, find the repo, see what's there:

```
$ unzip -q git_world.zip && cd gitquestion
$ ls
msg.txt
$ cat msg.txt
Hello Participant!
Welcome to Shaastra CTF 2027!!
We are glad you are here
Keep searching for the flag!
All the Best :)
```

Nothing in the current file (note the cheeky "2027"). On to the history:

```
$ git branch -a
* master
  side

$ git log --oneline
f1d52f5 last commit      (side only)
7aa8173 tenth commit
974315c nineth commit
...
fa82158 first commit
```

Two branches. `master` ends at the tenth commit; `side` has one extra "last
commit" on top.

## Walking the history

Instead of checking out commit by commit, I just dumped `msg.txt` at every commit
to watch the story unfold:

```bash
for c in $(git rev-list --reverse --all); do
  echo "== $(git log -1 --format='%h %s' $c) =="
  git show $c:msg.txt 2>/dev/null | tail -n1
done
```

The interesting lines:

```
d1f4af4 sixth commit    -> Here is the flag for you:
9033644 seventh commit  -> Here is the flag for you: Shaastra{m@
5f1fc36 fourth commit   -> This Commit helps you find 2nd part of flag
```

So the **seventh commit** leaks the first chunk: `Shaastra{m@`. And the **fourth
commit** is a signpost - it literally says *"This Commit helps you find 2nd part
of flag"* but the file body doesn't contain any flag text. That mismatch is the
hint: the 2nd part isn't in the file, it's somewhere else on that commit.

## The last part lives on the other branch

The prompt stressed "more than one branch", so I compared what each branch's tip
tree holds. Quick way: list every object and look for anything that isn't the
usual lone `msg.txt`.

```bash
$ git cat-file --batch-all-objects --batch-check | grep tree
...
fb1f2024... tree 71      # <- bigger than all the other 35-byte trees

$ git cat-file -p fb1f2024
100644 blob 54f67a5b...  flag.txt      # a second file!
100644 blob f769fe04...  msg.txt

$ git cat-file -p 54f67a5b
And here is the last part: _g1t_commit}
```

That `flag.txt` only exists in the tree of `f1d52f5` - the **side** branch's
"last commit". `master` never sees it. So:

- last part -> `_g1t_commit}`

## The missing middle: hidden in commit metadata

Two parts down, one to go, and the "2nd part" signpost commit had no flag text in
its file. Blobs are exhausted, so the only place left on a commit is its
*metadata* - author/committer/date. Dump the raw commit objects:

```bash
$ git cat-file -p 5f1fc36 | head
tree 876493f1...
parent d02ffa0a...
author ster_!n <ster--n@gitworld.example> 1736194003 +0530
committer ster_!n <ster--n@gitworld.example> 1736194003 +0530

fourth commit
```

Every other commit is authored by `user1`, `user2`, ... but the fourth commit -
the one that told us to look here - is authored by **`ster_!n`**. That's the
middle part. (You can also pull it straight out with
`git log --format='%an' | sort -u`, where `ster_!n` sticks out like a sore
thumb.)

- 2nd part -> `ster_!n`

## Assembling

| Part | Where | Value |
|------|-------|-------|
| 1st  | `seventh commit` -> `msg.txt` | `Shaastra{m@` |
| 2nd  | `fourth commit` -> **author name** | `ster_!n` |
| last | `side` branch `last commit` -> `flag.txt` | `_g1t_commit}` |

```
Shaastra{m@ster_!n_g1t_commit}
```

The commands I used, start to finish, are in [`solve.sh`](solve.sh).

Which, de-leeted, just reads **"master in git commit"** - `m@ster` + `!n` +
`g1t_commit`. A fitting name for a challenge that makes you rummage through two
branches, old file versions, a stray second file, and a forged author field.

**Flag:** `Shaastra{m@ster_!n_g1t_commit}`
