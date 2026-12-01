#!/usr/bin/env bash
# tools/pb/scratch_copy.sh — the sanctioned scratch copy (PLAYBOOK annex §A.7).
#
#   scratch_copy.sh <src> <dest> [--also-exclude <name>]…   a copy of the tree to plant a bug in, or run a mutant
#   scratch_copy.sh --selftest                              red-armed selftest in a temp folder
#
# Where <src> is a git repository the copy holds git's set (tracked files and untracked ones git does not ignore,
# `git --no-optional-locks ls-files -co --exclude-standard`, read-only: nothing in .git is written, .git is never
# copied); a tree with no repository, or one git cannot list, keeps its walk, the whole folder. From either, left
# out: .git .venv venv node_modules __pycache__ .pytest_cache dist at any depth, models data var output build at
# the root only (a nested one is source) - a folder git tracks a file under is kept - the extra names at any
# depth, a secret (.env, .env.<x>, .secrets; a .example .sample .template is kept) and, at the root and beside
# each plan (a folder holding a *implementation_plan.md), the files of images/ - the folder is kept, empty.
# .venv and node_modules are symlinked from <src> when they exist there, so the copy still runs; a guard names
# any secret that reached <dest>, never reading it. <dest> is resolved through pwd -P as <src> is; it must be
# absent or empty and must not sit inside <src>; nothing is ever deleted.
# Output: one counts line (dest, files, size, links, how listed), then === GO === or === NO-GO: <reason> ===
# (exit 0 / 1); a copy of zero files is NO-GO (annex §A.0: the verdict is derived from the counts).
set -uo pipefail

ANY=(.git .venv venv node_modules __pycache__ .pytest_cache dist)   # left out at any depth
ROOT=(models data var output build)                                 # left out at the root only: a nested one is source
EMPTIED=(images)                            # the folder is copied, its contents are not (root, beside each plan)
LINKS=(.venv node_modules)
PLAN_GLOB='*implementation_plan.md'

nogo() { echo "files=0 · dest=${2:--}"; echo "=== NO-GO: $1 ==="; return 1; }

have_git() { command -v git >/dev/null; }
git_ro() { git --no-optional-locks "$@"; }                       # the only way git is called: two read-only commands
present() { [[ -e "$1" || -L "$1" ]]; }                          # git lists a tracked file deleted since
is_secret() {                                                    # a name: .env, .secrets, .env.<x> (not a template)
  case "$1" in .env|.secrets) return 0 ;; .env.*.example|.env.*.sample|.env.*.template) return 1 ;;
    .env.example|.env.sample|.env.template) return 1 ;; .env.*) return 0 ;; esac
  return 1
}
guard_secrets() {                                                # names, never reads, a secret that reached <dest>
  local found
  found="$(cd "$1" && find . \( -name .env -o -name '.env.*' -o -name .secrets \) \
           ! -name '*.example' ! -name '*.sample' ! -name '*.template' -print | head -5 | tr '\n' ' ')"
  [[ -z "$found" ]] || { echo "$found"; return 1; }
}
canon() {                                                        # the dest as the source is: realpath, then its deepest
  local p d tail=""                                              # existing ancestor through pwd -P (Windows 8.3, /tmp)
  p="$(realpath -m -- "$1")" || return 1
  d="$p"
  while [[ ! -d "$d" ]]; do tail="/${d##*/}$tail"; d="${d%/*}"; [[ -n "$d" ]] || d=/; done
  d="$(cd "$d" && pwd -P)" || return 1
  printf '%s\n' "${d%/}$tail"
}
rescued() { [[ -n ${TRK[$1]+x} ]]; }                             # git tracks a file under this folder
emptied_here() { [[ -z "$1" || -n ${PLAN[$1]+x} ]]; }            # images/ in this folder (relative, "" the root) is emptied

in_list() { local n="$1" x; shift; for x in "$@"; do [[ "$x" == "$n" ]] && return 0; done; return 1; }

decide() {                                  # decide <folder> -> REPLY ok|drop, cached: is the folder's content copied
  local d="$1" pd="" x r
  [[ -z "$d" ]] && { REPLY=ok; return; }
  [[ -n ${DEC[$d]+x} ]] && { REPLY="${DEC[$d]}"; return; }
  [[ "$d" == */* ]] && pd="${d%/*}"
  x="${d##*/}"
  decide "$pd"; r="$REPLY"
  if [[ "$r" == drop ]] || is_secret "$x" || in_list "$x" "${EXTRA[@]}"; then r=drop
  elif { in_list "$x" "${ANY[@]}" || { [[ -z "$pd" ]] && in_list "$x" "${ROOT[@]}"; }; } && ! rescued "$d"; then r=drop
  elif in_list "$x" "${EMPTIED[@]}" && emptied_here "$pd"; then r=drop
  fi
  DEC[$d]="$r"; REPLY="$r"
}

repo_listing() {                            # RAW <- git's set, TRK <- the folders a tracked file sits under; 1: no repository
  local inside p d
  have_git || return 1
  inside="$(git_ro -C "$src" rev-parse --is-inside-work-tree 2>/dev/null)" || return 1
  [[ "$inside" == true ]] || return 1
  mapfile -d '' -t RAW < <(git_ro -C "$src" ls-files -co --exclude-standard -z 2>/dev/null && printf '/\0')
  [[ "${RAW[-1]:-}" == / ]] || return 1; unset 'RAW[-1]'
  mapfile -d '' -t TR < <(git_ro -C "$src" ls-files -z 2>/dev/null && printf '/\0')
  [[ "${TR[-1]:-}" == / ]] || return 1; unset 'TR[-1]'
  for p in "${TR[@]}"; do
    [[ "$p" == */* ]] || continue
    d="${p%/*}"
    while [[ -z ${TRK[$d]+x} ]]; do TRK[$d]=1; [[ "$d" == */* ]] || break; d="${d%/*}"; done
  done
}

walk_listing() {                            # RAW <- every file and link of the folder, the left-out folders never entered
  local n pr=()
  for n in "${ANY[@]}" "${EXTRA[@]}"; do pr+=(-o -name "$n"); done
  for n in "${ROOT[@]}"; do pr+=(-o -path "./$n"); done
  mapfile -d '' -t RAW < <(cd "$src" && find . \( "${pr[@]:1}" \) -prune -o \( -type f -o -type l \) -printf '%P\0')
}

copy() {                                    # copy <src> <dest> [extra names…]
  local src dest name files how=git links=() p d base
  local -a RAW=() TR=() KEPT=() EXTRA=("${@:3}")
  local -A DEC=() TRK=() PLAN=()
  src="$(cd "$1" 2>/dev/null && pwd -P)" || { nogo "no source folder: $1" "$2"; return 1; }
  dest="$(canon "$2")" || { nogo "cannot resolve $2" "$2"; return 1; }
  [[ "$dest/" == "$src/"* ]] && { nogo "dest sits inside the source: $dest" "$dest"; return 1; }
  [[ -e "$dest" && -n "$(ls -A "$dest" 2>&1)" ]] && { nogo "dest is not empty: $dest — use a fresh folder" "$dest"; return 1; }
  command -v rsync >/dev/null || { nogo "rsync not found" "$dest"; return 1; }
  if ! repo_listing; then how=walk; RAW=(); TRK=(); walk_listing; fi
  for p in "${RAW[@]}"; do [[ "${p##*/}" == $PLAN_GLOB && "$p" == */* ]] && PLAN[${p%/*}]=1; done
  [[ ${#RAW[@]} -gt 0 ]] && for p in "${RAW[@]}"; do
    [[ "$p" == */ ]] && continue                                 # a nested repository's folder
    d=""; [[ "$p" == */* ]] && d="${p%/*}"
    decide "$d"; [[ "$REPLY" == ok ]] || continue
    is_secret "${p##*/}" && continue
    present "$src/$p" || continue
    KEPT+=("$p")
  done
  mkdir -p "$dest" || { nogo "cannot create $dest" "$dest"; return 1; }
  if [[ ${#KEPT[@]} -gt 0 ]]; then
    printf '%s\0' "${KEPT[@]}" | rsync -a --no-r --from0 --files-from=- "$src/" "$dest/" || { nogo "rsync failed (exit $?)" "$dest"; return 1; }
  fi
  for d in "" "${!PLAN[@]}"; do                                  # images/ kept, empty: at the root and beside each plan
    decide "$d"; [[ "$REPLY" == ok ]] || continue
    for name in "${EMPTIED[@]}"; do [[ -d "$src/${d:+$d/}$name" ]] && mkdir -p "$dest/${d:+$d/}$name"; done
  done
  for name in "${LINKS[@]}"; do
    [[ -e "$src/$name" ]] && ln -s "$src/$name" "$dest/$name" && links+=("$name")
  done
  files=$(find "$dest" -type f | wc -l)
  echo "dest=$dest · files=$files · size=$(du -sh "$dest" | cut -f1) · linked=${links[*]:-none} · listed=$how · excluded=$((${#ANY[@]}+${#ROOT[@]}+${#EXTRA[@]}))"
  p="$(guard_secrets "$dest")" || { echo "=== NO-GO: a secret reached the copy: $p ==="; return 1; }
  [[ $files -gt 0 ]] || { echo "=== NO-GO: zero files copied — every file of the source sits in an excluded folder ==="; return 1; }
  echo "=== GO ==="
}

selftest() {
  local tmp tmpp out rc name mode checks=0 failed=0 fails=() keep=() real
  ok() { checks=$((checks+1)); [[ $2 -eq 0 ]] || { failed=$((failed+1)); fails+=("$1"); }; }
  have_git || { echo "checks=0"; echo "=== NO-GO: git not found (the repository fixtures need it) ==="; return 1; }
  tmp="$(mktemp -d "${TMPDIR:-/tmp}/scratch_copy_selftest.XXXXXX")" || { echo "checks=0"; echo "=== NO-GO: no temp folder ==="; return 1; }
  trap "rm -rf -- \"$tmp\"" EXIT                              # only what this selftest created, path fixed now
  tmpp="$(cd "$tmp" && pwd -P)"
  unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE
  export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 XDG_CONFIG_HOME="$tmpp/xdg" GIT_CEILING_DIRECTORIES="$tmpp"
  real="$(command -v git)"

  # fixture, written out here — never ANY/ROOT, or a name dropped there drops here too. mode: repo (git init, the
  # tracked files added) or plain (no repository). The two modes hold the same files.
  mkfix() {
    local d="$1" m="$2" n
    put() { mkdir -p "$(dirname "$d/$1")" && echo x > "$d/$1"; }
    mkdir -p "$d" && [[ $m == repo ]] && git -C "$d" init -q 2>/dev/null
    printf 'ignored.txt\ncache/\n' > "$d/.gitignore"
    for n in top.txt untracked.txt ignored.txt cache/c.bin keep/kept.txt rescued/dist/tracked.txt output/tracked.txt \
             .env .env.local keep/.env.prod .secrets/key .env.example keep/.env.sample x.env \
             images/f.png docs/images/logo.txt milestones/m1/images/f.png; do put "$n"; done
    echo "# plan" > "$d/milestones/m1/m1_implementation_plan.md"
    ln -s kept.txt "$d/keep/link"; ln -s ../docs "$d/keep/dlink"
    for n in models data var build; do put "$n/planted"; put "keep/$n/planted"; done
    put keep/output/planted
    for n in .venv venv node_modules __pycache__ .pytest_cache dist; do put "$n/planted"; put "keep/$n/planted"; done
    if [[ $m == repo ]]; then
      put gone.txt
      git -C "$d" add -f -- .gitignore top.txt keep/kept.txt keep/link keep/dlink rescued/dist/tracked.txt \
        output/tracked.txt gone.txt 2>/dev/null && rm "$d/gone.txt"
    fi
  }
  mkmini() { mkdir -p "$1" && echo x > "$1/one.txt" && [[ $2 == repo ]] && git -C "$1" init -q 2>/dev/null && git -C "$1" add one.txt; }
  lst() { (cd "$1" && find . -mindepth 1 \( -type f -o -type l -o -type d -empty \) | LC_ALL=C sort); }
  snap() { (cd "$1/.git" && find . -type f -exec md5sum {} + | LC_ALL=C sort | md5sum); }
  leaked_secret() { find "$1" \( -name .env -o -name '.env.*' -o -name .secrets \) ! -name '*.example' ! -name '*.sample' | wc -l; }

  # what each mode's copy must hold, sorted as lst prints it
  local common="./.env.example ./.gitignore ./.venv ./docs/images/logo.txt ./images ./keep/.env.sample ./keep/build/planted
    ./keep/data/planted ./keep/dlink ./keep/kept.txt ./keep/link ./keep/models/planted ./keep/output/planted ./keep/var/planted
    ./milestones/m1/images ./milestones/m1/m1_implementation_plan.md ./node_modules ./top.txt ./untracked.txt ./x.env"
  local exp_repo exp_plain
  exp_repo="$(printf '%s\n' $common ./output/tracked.txt ./rescued/dist/tracked.txt | LC_ALL=C sort)"
  exp_plain="$(printf '%s\n' $common ./cache/c.bin ./ignored.txt | LC_ALL=C sort)"

  for mode in repo plain; do
    local src="$tmp/src_$mode" want; want="exp_$mode"; want="${!want}"
    mkfix "$src" $mode
    out="$(copy "$src" "$tmp/d_$mode")"; rc=$?
    [[ $rc -eq 0 && "$out" == *"=== GO ==="* ]]; ok "[$mode] the clean copy: GO, exit 0" $?
    [[ "$out" == *"listed=$([[ $mode == repo ]] && echo git || echo walk) "* ]]; ok "[$mode] the counts line says how the list was made" $?
    [[ "$(lst "$tmp/d_$mode")" == "$want" ]]; ok "[$mode] the copy holds exactly its list (git's set in a repository, the walk outside one)" $?
    if [[ $mode == repo ]]; then
      [[ ! -e "$tmp/d_repo/ignored.txt" && ! -e "$tmp/d_repo/cache" && -f "$tmp/d_repo/untracked.txt" ]]
    else
      [[ -f "$tmp/d_plain/ignored.txt" && -f "$tmp/d_plain/cache/c.bin" && -f "$tmp/d_plain/untracked.txt" ]]
    fi
    ok "[$mode] a git-ignored file: out of a repository's copy, kept by the walk; an untracked one kept by both" $?
    [[ ! -e "$tmp/d_$mode/gone.txt" && ! -e "$tmp/d_$mode/.git" ]]; ok "[$mode] a tracked file deleted since is no failure; .git is never copied" $?
    [[ "$(leaked_secret "$tmp/d_$mode")" -eq 0 && -f "$tmp/d_$mode/.env.example" && -f "$tmp/d_$mode/keep/.env.sample" && -f "$tmp/d_$mode/x.env" ]]
    ok "[$mode] no .env, .env.<x> or .secrets in the copy; a .example, a .sample and x.env are kept" $?
    [[ -f "$tmp/d_$mode/keep/models/planted" && -f "$tmp/d_$mode/keep/data/planted" && -f "$tmp/d_$mode/keep/build/planted" \
       && ! -e "$tmp/d_$mode/models" && ! -e "$tmp/d_$mode/data" && ! -e "$tmp/d_$mode/var" && ! -e "$tmp/d_$mode/build" \
       && ! -e "$tmp/d_$mode/keep/dist" && ! -e "$tmp/d_$mode/dist" && ! -e "$tmp/d_$mode/keep/.venv" ]]
    ok "[$mode] models data var build: left out at the root only (a nested one is copied); dist and the caches at any depth" $?
    [[ -d "$tmp/d_$mode/images" && -z "$(find "$tmp/d_$mode/images" -mindepth 1)" && -d "$tmp/d_$mode/milestones/m1/images" \
       && -z "$(find "$tmp/d_$mode/milestones/m1/images" -mindepth 1)" && -f "$tmp/d_$mode/docs/images/logo.txt" ]]
    ok "[$mode] images/ emptied at the root and beside a plan, copied whole elsewhere" $?
    [[ -L "$tmp/d_$mode/.venv" && "$(readlink "$tmp/d_$mode/.venv")" == "$tmpp/src_$mode/.venv" && -L "$tmp/d_$mode/node_modules" \
       && -L "$tmp/d_$mode/keep/link" && -L "$tmp/d_$mode/keep/dlink" && ! -e "$tmp/d_$mode/venv" ]]
    ok "[$mode] .venv and node_modules are symlinks to the source's; the source's own links stay links" $?
    out="$(copy "$src" "$tmp/e_$mode" keep)"; rc=$?
    [[ $rc -eq 0 && ! -e "$tmp/e_$mode/keep" && -f "$tmp/e_$mode/top.txt" ]]; ok "[$mode] --also-exclude drops one more folder, at any depth" $?
    out="$(copy "$src" "$tmp/d_$mode")"; rc=$?
    [[ $rc -eq 1 && "$out" == *"=== NO-GO: dest is not empty"* ]]; ok "[$mode] a dest that is not empty → NO-GO" $?
    out="$(copy "$src" "$src/inner")"; rc=$?
    [[ $rc -eq 1 && "$out" == *"inside the source"* && ! -e "$src/inner" ]]; ok "[$mode] a dest inside the source → NO-GO, nothing created" $?
    mkmini "$tmp/ms_$mode" $mode; ln -s "$tmpp/ms_$mode" "$tmp/lnk_$mode"
    out="$(copy "$tmp/ms_$mode" "$tmp/lnk_$mode/inner")"; rc=$?
    [[ $rc -eq 1 && "$out" == *"inside the source"* && ! -e "$tmp/ms_$mode/inner" ]]
    ok "[$mode] a dest reached through a symlinked folder, resolved as the source is → NO-GO, nothing created" $?
    mkdir -p "$tmp/bare_$mode/models" && echo x > "$tmp/bare_$mode/models/planted"; [[ $mode == repo ]] && git -C "$tmp/bare_$mode" init -q 2>/dev/null
    out="$(copy "$tmp/bare_$mode" "$tmp/b_$mode")"; rc=$?
    [[ $rc -eq 1 && "$out" == *"files=0 "* && "${out##*$'\n'}" == "=== NO-GO: zero files copied"* ]]
    ok "[$mode] a source whose one file sits in an excluded folder → files=0 → NO-GO, the last line" $?
    out="$(rsync() { return 23; }; copy "$src" "$tmp/f_$mode")"; rc=$?
    [[ $rc -eq 1 && "${out##*$'\n'}" == "=== NO-GO: rsync failed (exit 23) ===" ]]; ok "[$mode] PLANT rsync fails → NO-GO naming its exit code" $?
    out="$(have_git() { return 1; }; copy "$src" "$tmp/g_$mode")"; rc=$?
    [[ $rc -eq 0 && "$out" == *"listed=walk "* && -f "$tmp/g_$mode/ignored.txt" ]]
    ok "[$mode] git cannot be called → the walk, the whole folder, GO" $?

    # PLANTS: each breaks one rule and must turn its check red (the effect named, the rule's own check would fail)
    out="$(is_secret() { return 1; }; copy "$src" "$tmp/p1_$mode")"; rc=$?
    [[ $rc -eq 1 && "$out" == *"a secret reached the copy: "*".env"* && "$(leaked_secret "$tmp/p1_$mode")" -gt 0 ]]
    ok "[$mode] PLANT the .env exclusion dropped → the secrets appear → the guard names them, NO-GO" $?
    out="$(is_secret() { return 1; }; guard_secrets() { return 0; }; copy "$src" "$tmp/p2_$mode")"; rc=$?
    [[ $rc -eq 0 && "$(leaked_secret "$tmp/p2_$mode")" -gt 0 && -f "$tmp/p2_$mode/.env" ]]
    ok "[$mode] PLANT the exclusion and its guard dropped → .env is copied → the no-secret check turns red" $?
    out="$(ANY+=("${ROOT[@]}"); ROOT=(); copy "$src" "$tmp/p3_$mode")"; rc=$?
    [[ $rc -eq 0 && ! -e "$tmp/p3_$mode/keep/models/planted" ]]; ok "[$mode] PLANT the root-only anchor removed → the nested models/ is dropped → the anchor check turns red" $?
    out="$(ANY=(.git .venv venv node_modules __pycache__ .pytest_cache); copy "$src" "$tmp/p4_$mode")"; rc=$?
    [[ $rc -eq 0 && -f "$tmp/p4_$mode/dist/planted" && -f "$tmp/p4_$mode/keep/dist/planted" ]]
    ok "[$mode] PLANT \`dist\` removed from the any-depth list → its files appear → the leak check turns red" $?
    out="$(emptied_here() { return 1; }; copy "$src" "$tmp/p5_$mode")"; rc=$?
    [[ $rc -eq 0 && -f "$tmp/p5_$mode/images/f.png" ]]; ok "[$mode] PLANT images/ not emptied → its file appears → the images check turns red" $?
    out="$(emptied_here() { return 0; }; copy "$src" "$tmp/p6_$mode")"; rc=$?
    [[ $rc -eq 0 && ! -e "$tmp/p6_$mode/docs/images/logo.txt" ]]; ok "[$mode] PLANT images/ emptied at any depth → docs/images/logo.txt is lost → the check turns red" $?
    out="$(canon() { case "$1" in /*) printf '%s\n' "$1" ;; *) printf '%s\n' "$PWD/$1" ;; esac; }
           copy "$tmp/ms_$mode" "$tmp/lnk_$mode/inner")"; rc=$?
    [[ $rc -eq 0 && -d "$tmp/ms_$mode/inner" ]]
    ok "[$mode] PLANT a dest not resolved through the symlinked folder → created inside the source → the check turns red" $?
  done

  # git's side, in a repository only: read-only, and the list the only thing the copy asks it
  local gl="$tmp/git.log" before after
  mkdir -p "$tmp/shim" && printf '#!/bin/sh\necho "$*" >> "%s"\nexec "%s" "$@"\n' "$gl" "$real" > "$tmp/shim/git" && chmod +x "$tmp/shim/git"
  before="$(snap "$tmp/src_repo")"
  out="$(PATH="$tmp/shim:$PATH" copy "$tmp/src_repo" "$tmp/h1")"; rc=$?
  after="$(snap "$tmp/src_repo")"
  [[ $rc -eq 0 && -s "$gl" && "$before" == "$after" ]]; ok "[repo] .git is byte for byte the same after a copy (nothing written)" $?
  [[ -z "$(grep -vE '^--no-optional-locks -C [^ ]+ (rev-parse --is-inside-work-tree|ls-files -co --exclude-standard -z|ls-files -z)$' "$gl" | sed 's/^--no-optional-locks //')" ]]
  ok "[repo] git is called read-only and only as rev-parse and ls-files (the shim's log)" $?
  out="$(repo_listing() { return 1; }; copy "$tmp/src_repo" "$tmp/h3")"; rc=$?
  [[ $rc -eq 0 && -f "$tmp/h3/ignored.txt" && -f "$tmp/h3/cache/c.bin" && "$out" == *"listed=walk "* ]]
  ok "[repo] PLANT the list back to the whole tree → the git-ignored files are copied → the git's-set check turns red" $?
  out="$(rescued() { return 1; }; copy "$tmp/src_repo" "$tmp/h4")"; rc=$?
  [[ $rc -eq 0 && ! -e "$tmp/h4/rescued" && ! -e "$tmp/h4/output" ]]
  ok "[repo] PLANT the tracked-folder rescue dropped → the tracked dist/ and output/ files are lost → the check turns red" $?
  out="$(present() { return 0; }; copy "$tmp/src_repo" "$tmp/h5" 2>/dev/null)"; rc=$?
  [[ $rc -eq 1 && "${out##*$'\n'}" == "=== NO-GO: rsync failed (exit 23) ===" ]]
  ok "[repo] PLANT the deleted tracked file listed anyway → rsync cannot read it → NO-GO" $?
  [[ -f "$tmp/d_repo/rescued/dist/tracked.txt" && -f "$tmp/d_repo/output/tracked.txt" && ! -e "$tmp/d_plain/rescued" && ! -e "$tmp/d_plain/output" ]]
  ok "a folder git tracks a file under is kept (a root name too); with no repository the names are left out" $?
  out="$(git_ro() { git --no-optional-locks "$@"; git -C "$tmp/src_repo" add -A; }; copy "$tmp/src_repo" "$tmp/h2")"; rc=$?
  [[ "$(snap "$tmp/src_repo")" != "$before" ]]; ok "[repo] PLANT (last: it rewrites the fixture) a git call that writes (git add) → the index changes → the byte-for-byte check turns red" $?

  echo "checks=$checks · passed=$((checks-failed)) · failed=$failed"
  for name in "${fails[@]}"; do echo "FAIL $name"; done
  if [[ $checks -gt 0 && $failed -eq 0 ]]; then echo "=== GO ==="; else echo "=== NO-GO: $failed check(s) failed ==="; return 1; fi
}

case "${1:-}" in
  --selftest) selftest; exit $? ;;
  -h|--help) sed -n '2,20p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
esac
[[ $# -ge 2 ]] || { nogo "usage: scratch_copy.sh <src> <dest> [--also-exclude <name>]…"; exit 1; }
src="$1"; dest="$2"; shift 2; extra=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    --also-exclude) [[ $# -ge 2 ]] || { nogo "--also-exclude needs a name" "$dest"; exit 1; }; extra+=("$2"); shift 2 ;;
    *) nogo "unknown argument: $1" "$dest"; exit 1 ;;
  esac
done
copy "$src" "$dest" "${extra[@]}"
