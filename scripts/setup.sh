#!/bin/sh
# Downloads the study repositories, at the exact commits the roadmap was written against, into repos/,
# with Amey Thakur's question file, and the official exam guide v1.2 into pdfs/.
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

sha() { if command -v shasum >/dev/null; then shasum -a 256 "$1"; else sha256sum "$1"; fi | cut -d' ' -f1; }
good() { [ -f "$1" ] && [ "$(sha "$1")" = "$2" ]; } # good <file> <sha256>

save() { # save <name> <file> <sha256> <url>
  if good "$2" "$3"; then echo "ok      $1"
  elif [ -e "$2" ]; then echo "BROKEN  $1 differs from the expected file: move $2 away, then run this again" >&2; failed=1
  elif curl -fsSL -o "$tmp/download" "$4" && good "$tmp/download" "$3" && mv "$tmp/download" "$2"
  then echo "saved   $1"
  else echo "FAILED  $1: download it from $4" >&2; failed=1
  fi
}

# Only the question file: the whole repository is 60 MB. The commit is also in check_duplicates.py.
save "Amey Thakur's questions" thakur-question-bank.json b7efce9ab91e8bdcac45cbdd01a68c164f575bd17a2b76a4d48638fe8ad01871 \
  https://raw.githubusercontent.com/Amey-Thakur/CLAUDE-CERTIFICATIONS/e921bd2084dfcf1b6f77cb0ef95cb0975ed332df/question-bank.json

guide=../pdfs/exam-guide-v1.2.pdf
sum=61dd1d423343aa63a46ee2a536d9f3fcb7b0ffd7f0753782d24fcf6968608900
save "exam guide v1.2" "$guide" "$sum" \
  'https://cc.sj-cdn.net/instructor/34hhd92iyp94a0gtbr15cy5jk/public/1796944047/Claude+Certified+Architect+-+Foundations+Exam+Guide+%28v1.2%29.pdf'

# Tells the pages that they can open the local guide instead of the online one
if good "$guide" "$sum"; then echo 'window.localGuide = true;' > ../pdfs/ready.js; else rm -f ../pdfs/ready.js; fi

exit "$failed"
