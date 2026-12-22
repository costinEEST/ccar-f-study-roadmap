#!/bin/sh
# Downloads the study repositories, at the exact commits the roadmap was written against, into repos/,
# and the official exam guide v1.2 into pdfs/.
# Safe to run again after an interruption: a repository only appears here once it is complete.
# Existing folders are never changed. The exit status is 0 only if everything is in place. To update one:
#   git -C <folder> fetch --depth 1 origin HEAD && git -C <folder> checkout FETCH_HEAD
set -eu
mkdir -p "$(dirname "$0")/../repos" "$(dirname "$0")/../pdfs"
cd "$(dirname "$0")/../repos"

tmp=$(mktemp -d ./.clone-tmp.XXXXXX)
trap 'rm -rf "$tmp"' EXIT
trap 'exit 130' INT TERM HUP
failed=0

get() { # get <owner/repo> <commit>
  dir=${1#*/}
  if [ -e "$dir" ]; then
    # --git-dir stops git from finding the parent repository when this one is broken
    head=$(git --git-dir="$dir/.git" rev-parse --verify -q HEAD 2>/dev/null) || head=
    if [ "$head" = "$2" ]; then echo "ok      $dir"
    elif [ -n "$head" ]; then echo "OTHER   $dir is at $head, not $2: left as it is" >&2; failed=1
    else echo "BROKEN  $dir is incomplete: move it away, then run this again" >&2; failed=1
    fi
    return
  fi
  if git init -q "$tmp/$dir" &&
    git -C "$tmp/$dir" remote add origin "https://github.com/$1.git" &&
    git -C "$tmp/$dir" fetch -q --depth 1 origin "$2" &&
    git -C "$tmp/$dir" checkout -q --detach FETCH_HEAD &&
    [ "$(git -C "$tmp/$dir" rev-parse HEAD)" = "$2" ] &&
    mv "$tmp/$dir" "$dir"
  then echo "cloned  $dir"
  else echo "FAILED  $dir: run this again to retry" >&2; failed=1
  fi
}

get ilouhmam2/ccar-f-claude-certified-architect-study-guide 11524579c6f2566b699c5ea6024fa46f71dfcd20
get argami/ccarf-rpg f1eedbcd42e6281198a5224bd427bda98eaafd77
get argami/ccarflashcards c6792b3f5589b7e1470dbc50379111f0d9e870d6
get utkarsh1agarwal/claude-architect-exam-guide 2849ab6ee49e9295ac460cbc8327bc3a890ab75a
get preporato/claude-certification-guide eab02948a33b5d15408486716f25d7d88d38d3cd
get vkorost/claude-certified-architect-guide f388d9ec4388ea4ad6bc194e3963fd82c36f0737
get paullarionov/claude-certified-architect 221aea1895058c10f609b064ebb8843455016adb
get dip4k/claude_cert_architect_foundation_prep cdcd5e59f25d5added97507dfad5579f0138d2be

guide=../pdfs/exam-guide-v1.2.pdf
url='https://cc.sj-cdn.net/instructor/34hhd92iyp94a0gtbr15cy5jk/public/1796944047/Claude+Certified+Architect+-+Foundations+Exam+Guide+%28v1.2%29.pdf'
sum=61dd1d423343aa63a46ee2a536d9f3fcb7b0ffd7f0753782d24fcf6968608900
sha() { if command -v shasum >/dev/null; then shasum -a 256 "$1"; else sha256sum "$1"; fi | cut -d' ' -f1; }
good() { [ -f "$1" ] && [ "$(sha "$1")" = "$sum" ]; }
if good "$guide"; then echo "ok      exam guide v1.2"
elif [ -e "$guide" ]; then echo "BROKEN  exam guide v1.2 differs from the official file: move it away, then run this again" >&2; failed=1
elif curl -fsSL -o "$tmp/guide.pdf" "$url" && good "$tmp/guide.pdf" && mv "$tmp/guide.pdf" "$guide"
then echo "saved   exam guide v1.2"
else echo "FAILED  exam guide v1.2: download it from $url" >&2; failed=1
fi

# Tells the pages that they can open the local guide instead of the online one
if good "$guide"; then echo 'window.localGuide = true;' > ../pdfs/ready.js; else rm -f ../pdfs/ready.js; fi

exit "$failed"
