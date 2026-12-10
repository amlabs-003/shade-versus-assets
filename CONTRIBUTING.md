# Contributing to this repository

## Main is never force-updated

Not by a lane, not by an agent, not to tidy history. History that is already on main stays on main.

If a push is rejected as non-fast-forward, someone else pushed first. Bring the remote in and put your
work on top of it:

```
git fetch origin main
git rebase origin/main
```

or, if your work is a single commit and a rebase would drag in commits that are not yours:

```
git reset --hard origin/main
git cherry-pick <your-commit>
```

then `git push origin main`.

Not an option: `git push --force`, `--force-with-lease`, resetting the remote, rewriting history to
make a push land, or deleting and re-pushing the branch. Two lanes rewriting main in the same hour is
how a night's work disappears without anyone noticing until it is needed.

If a rebase or cherry-pick conflicts in a file another lane owns, stop and ask that lane. Do not
resolve it by picking a side.

## A rejected push is not evidence that main was rewritten

A rejected push means someone pushed first. Nothing more. Before anyone says a commit was lost, prove
it from the commit graph:

```
curl -s -H "Authorization: Bearer $TOKEN" \
  "https://api.github.com/repos/amlabs-003/shade-versus-assets/compare/<old>...<new>"
```

`"status": "ahead"` with `"behind_by": 0` means the old commit is an ancestor of the new one and
nothing was lost. `"diverged"` is the case that needs attention.

Do not read repository state through a `raw.githubusercontent.com/.../main/...` URL. It can serve
cached content for a branch and show you the pre-change version of a file that has already changed,
which looks exactly like a lost commit. Pin the URL to a commit hash instead, or use the commit graph.

A `git fetch --depth 1` into a shallow clone prints `(forced update)` for an ordinary fast-forward,
because the shallow clone cannot see the parent. That line is not evidence of a rewrite either.

## Checking your work landed

A push that exits 0 is not proof the content is on main at the tip someone else will read:

```
git fetch origin main
git log --oneline -1 origin/main
git ls-tree -r --long origin/main <the path you added>
```

For a binary, compare sizes, or fetch the blob back and compare its hash against your copy.

## Binaries

Images, clips and zips are committed directly. There is no Git LFS configuration here, so a binary is
a binary in the history: check the size before adding a new one.
