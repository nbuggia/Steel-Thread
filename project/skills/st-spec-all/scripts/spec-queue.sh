#!/bin/sh
# List every unfinished task in the project's task list with how far its intake,
# spec, and prototype have got, and the next action for the st-spec-all skill.
#
#   sh spec-queue.sh [project-dir]
#
# The list is docs/TASKS.md, or another system .steel-thread/config.json names;
# then the st-tasks skill's task_list.py reads it, which needs python3.
#
# Prints one tab-separated row per task, in the list's order (milestones in order,
# rows in priority order), after a header row. Finished milestones and tasks that
# are done or dropped are left out. "-" means empty or not there.
#
# Columns: id, action, status, intake, spec, open, prototype, design, folder, task, notes
#
#   intake         "none", "draft", or "complete". Anything but status: Complete, or
#                  Closed, its older word, is a draft, and so is a notes.md, its older
#                  form, when there is no spec
#   spec, design   the status: line of spec.md and design.md, lowercased,
#                  or "none"
#   open           how many [NEEDS DECISION markers spec.md still has
#   prototype      "none", "draft" (README.md has no Answer yet), "waiting" (it has
#                  one, and the customer hasn't settled it), or "complete". With no
#                  status: line, an Answer means complete
#   action         past-spec   has a design, or is awaiting test: not this skill's
#                  done        the spec is Approved
#                  no-spec     Notes start "No spec": judged not to need one
#                              ("No spec: Trivial, ..." for a Trivial change)
#                  intake      it is in Planning, and the customer has to settle its intake
#                  try-prototype  it is in Planning, and the customer has to try its
#                              prototype and settle it
#                  needs-you   the customer has to answer something else first: Notes
#                              start "Needs you:", or the spec is Blocked. An older
#                              list's "blocked" status counts too
#                  prototype   a prototype has to be built or answered
#                  continue    a Draft spec to finish
#                  assess      nothing yet: decide whether it needs a spec
#
# It only reads files. Work folders are found by task ID, never by search.

set -eu

ROOT=${1:-.}
TASKS="$ROOT/docs/TASKS.md"
CONFIG="$ROOT/.steel-thread/config.json"
READER="$(dirname "$0")/../../st-tasks/scripts/task_list.py"

ELSEWHERE=
if [ -f "$CONFIG" ] && grep -q '"tasks"[[:space:]]*:' "$CONFIG"; then
  # Read it now, so that a list that can't be read stops here and says why.
  ELSEWHERE=1
  LISTED=$(python3 "$READER" --rows --project "$ROOT")
elif [ ! -f "$TASKS" ]; then
  echo "No docs/TASKS.md in $ROOT" >&2
  exit 1
fi

US=$(printf '\037')

lower() { printf '%s' "$1" | tr '[:upper:]' '[:lower:]'; }

# The first word of a document's frontmatter status: line, or "none".
doc_status() {
  if [ ! -f "$1" ]; then echo none; return; fi
  s=$(awk '
    NR == 1 { if ($0 != "---") exit; next }
    $0 == "---" { exit }
    /^status:/ { sub(/^status:[ \t]*/, ""); print; exit }
  ' "$1")
  set -- $s
  lower "${1:-unknown}"
}

# Whether a prototype README's Answer section has anything in it, apart from
# blank lines and HTML comments.
answered() {
  awk '
    !a && /^#+[ \t]+Answer[ \t]*$/ { a = 1; match($0, /^#+/); lvl = RLENGTH; next }
    a && /^#+[ \t]/ { match($0, /^#+/); if (RLENGTH <= lvl) exit; next }
    a {
      line = $0
      if (c) {
        q = index(line, "-->")
        if (!q) next
        c = 0; line = substr(line, q + 3)
      }
      while ((p = index(line, "<!--")) > 0) {
        rest = substr(line, p + 4); q = index(rest, "-->")
        if (q) line = substr(line, 1, p - 1) substr(rest, q + 3)
        else { line = substr(line, 1, p - 1); c = 1 }
      }
      if (line ~ /[^ \t]/) found = 1
    }
    END { exit found ? 0 : 1 }
  ' "$1"
}

# The task rows of unfinished milestones, as id, task, priority, status, notes,
# separated by the unit separator so empty cells survive read.
rows() {
  if [ -n "$ELSEWHERE" ]; then
    if [ -n "$LISTED" ]; then printf '%s\n' "$LISTED"; fi
    return
  fi
  US="$US" awk '
    BEGIN { US = ENVIRON["US"] }
    /^##[ \t]/ {
      finished = index($0, "✓") > 0
      next
    }
    /^\|[ \t]*T-[0-9]+[ \t]*\|/ {
      if (finished) next
      line = $0
      gsub(/\\\|/, "\001", line)
      n = split(line, c, "|")
      notes = c[6]
      for (i = 7; i < n; i++) notes = notes "|" c[i]
      c[6] = notes
      out = ""
      for (i = 2; i <= 6; i++) {
        gsub(/^[ \t]+/, "", c[i]); gsub(/[ \t]+$/, "", c[i])
        gsub("\001", "|", c[i]); gsub(/\t/, " ", c[i])
        out = out (i > 2 ? US : "") c[i]
      }
      print out
    }
  ' "$TASKS"
}

dash() { if [ -n "$1" ]; then printf '%s' "$1"; else printf -- '-'; fi; }

printf 'id\taction\tstatus\tintake\tspec\topen\tprototype\tdesign\tfolder\ttask\tnotes\n'

rows | while IFS="$US" read -r id title priority status notes; do
  case $(lower "$status") in
    done*|dropped*) continue ;;
  esac

  folder=
  for d in "$ROOT/docs/work/$id" "$ROOT/docs/work/$id"-*; do
    if [ -d "$d" ]; then folder=$d; break; fi
  done

  intake=none spec=none design=none prototype=none open=0
  if [ -n "$folder" ]; then
    spec=$(doc_status "$folder/spec.md")
    design=$(doc_status "$folder/design.md")
    if [ -f "$folder/spec.md" ]; then
      open=$(grep -c '\[NEEDS DECISION' "$folder/spec.md" || true)
    fi
    intake=$(doc_status "$folder/intake.md")
    case $intake in
      complete|closed) intake=complete ;;
      none) if [ "$spec" = none ] && [ -f "$folder/notes.md" ]; then intake=draft; fi ;;
      *) intake=draft ;;
    esac
    if [ -f "$folder/prototype/README.md" ]; then
      prototype=$(doc_status "$folder/prototype/README.md")
      case $prototype in
        complete|closed) prototype=complete ;;
        *)
          if ! answered "$folder/prototype/README.md"; then prototype=draft
          elif [ "$prototype" = unknown ]; then prototype=complete
          else prototype=waiting; fi ;;
      esac
    elif [ -d "$folder/prototype" ]; then
      prototype=draft
    fi
  fi

  lstatus=$(lower "$status")
  lnotes=$(lower "$notes")
  if [ "$design" != none ]; then action=past-spec
  else case $lstatus in
    "awaiting test"*) action=past-spec ;;
    *)
      needs=
      case $lstatus in blocked*) needs=1 ;; esac
      # Formatting before the words, such as bold, doesn't hide them.
      case $(printf '%s' "$lnotes" | sed 's/^[-*_ ]*//') in "needs you:"*) needs=1 ;; esac
      # In progress is the customer's yes, whatever the documents say.
      planning=1
      case $lstatus in "in progress"*) planning= ;; esac
      if [ -n "$planning" ] && [ "$intake" = draft ]; then action=intake
      elif [ -n "$planning" ] && [ "$prototype" = waiting ]; then action=try-prototype
      elif [ -n "$needs" ] || [ "$spec" = blocked ]; then action=needs-you
      elif [ "$prototype" = draft ]; then action=prototype
      elif [ "$spec" = approved ]; then action=done
      elif [ "$spec" != none ]; then action=continue
      else case $lnotes in
        "no spec"*) action=no-spec ;;
        *) action=assess ;;
      esac
      fi ;;
  esac
  fi

  rel=
  [ -n "$folder" ] && rel=${folder#"$ROOT/"}
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' \
    "$id" "$action" "$status" "$intake" "$spec" "$open" "$prototype" "$design" \
    "$(dash "$rel")" "$title" "$(dash "$notes")"
done
