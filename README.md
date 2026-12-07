# Comp-BOLT

**Comp** **B**io project **O**rganization, **L**ogging, and **T**racing.

v0.1.0

Comp-BOLT is a command-line tool for keeping exploratory computational biology work organized. It brings project and experiment descriptions, status reviews, notes, and saved command output together with the code and files they describe. It is intended for quick, exploratory analyses rather than fully documented end-to-end pipelines.

Use `bolt init` to start a project and `bolt new` to create experiments. Each tracked project or experiment directory gets a hidden `.bolt.yml` metadata file. Experiment directories can be nested. Add notes and results as you work, review experiment status, and generate a Markdown report with `bolt log`.



## Installation

NOTE python 3.8 or higher required. 

On FH cluster run this before installing. This ensures comp-bolt uses the correct python version without having to reload python after using other software:
```bash
ml Miniforge3
```

Install:
```bash
pip install git+https://github.com/isabelleduplessis/comp-bolt.git
```

or, from a local clone:

```bash
git clone https://github.com/isabelleduplessis/comp-bolt.git
cd comp-bolt
pip install .
```

This installs the `bolt` command on your `PATH`.

### Bonus
I added this to my .bash_profile so that my directories are color coded based on whether they contain bolt files or not, which lets me know without checking which directories I need to update the documentation for:
```
ls() { local b=${1:-.} s= d n; for d in "${b%/}"/*/; do [[ -e ${d}.bolt.yml ]] && { n=${d%/}; n=${n##*/}; s+="s/\x1b\[01;34m$n\x1b\[0m/\x1b[01;35m$n\x1b[0m/;"; }; done; s+='s/\x1b\[01;34m/\x1b[01;36m/g'; command ls --color=always -C -w "$(tput cols)" "$@" | sed "$s"; }
```

## Easy Getting Started

For simplest use starting out, use `bolt init`, `bolt new`, `bolt review`, and `bolt log`. Run commands from within a project or experiment when they operate on the current directory.


### `bolt init`

Create a new project directory.

```bash
bolt init "ID002_spneumoniae_phylogeny"
bolt init "ID002_spneumoniae_phylogeny" -d "Placing a low coverage S. pneumoniae genome in a phylogeny"
```

If `-d`/`--description` is omitted, you'll be prompted for a description.

### `bolt new`

Create a new experiment directory inside a project. You can run it from within
an existing project or experiment, and experiments can be nested. New
experiments start with `in progress` status. If the target directory already
exists and is not yet tracked by Bolt, it is adopted as an experiment.

```bash
bolt new "pathphynder"
bolt new "pathphynder" -d "Testing PathPhynder placement using different reference genomes"
```

### `bolt review`

Review an experiment and record its status. Searches the current
project/experiment and nested experiments up to three directory levels below
it, so you can review nested experiments without changing directories.

```bash
bolt review                            # lists every in-progress experiment, e.g.:
                                        #   [1] ./mapping
                                        #   [2] ./phylogeny/pathphynder
bolt review pathphynder                # review a specific experiment by name
bolt review ./phylogeny/pathphynder    # or by relative path, if names collide
```

You'll be prompted for a status (`[c]omplete`, `[p]in progress`,
`[i]nconclusive`, or `[f]ail`) and a short status description. You can review
an experiment multiple times; the full review history is kept, and the most
recent review becomes its current status. Archived experiments are excluded
from review selection.

**In-progress warning:** Bolt commands other than `bolt log`, when run inside
a project, print a non-blocking warning if any non-archived experiments in
that project are still in progress. Run `bolt review` to update their status.

### `bolt log`

Generate a report from the current project or experiment and its nested
experiments, searching at most three directory levels below the selected
directory. The Markdown report is printed to stdout by default; archived
experiments are excluded.

```bash
bolt log                     # report for the current directory
bolt log > report.md         # save the report
bolt log pathphynder         # report for a named child directory
bolt log --plain             # plain text instead of Markdown
```

The report includes a nested experiment tree, counts by status, and each
experiment's description, current status, latest review, review history,
notes, and saved results. A project report also includes the project
description and creation time.

## More Options

### `bolt note`

Add a timestamped note to the current project or experiment.

```bash
bolt note "Received additional sequencing data."
bolt note                 # prompts you to type the note
bolt note -e / --edit     # fix a typo in an existing note (no history kept)
bolt note -v              # print notes for this directory and experiments up to 3 levels below
```

`--edit` lets you select and replace an existing note's text; it does not add
an edit-history entry. `--view` displays notes grouped by relative directory.

### `bolt result`

Save multiline text (for example, command output) as a timestamped result on
the current project or experiment. Pipe output in, or paste it interactively
and finish with Ctrl+D. Results appear in `bolt log` reports.

```bash
some-command | bolt result
bolt result                 # paste text interactively
bolt result --remove        # select and remove a saved result
```

### `bolt update`

Update the description of a project or experiment directory. The command
prompts for a new description; leave it blank to keep the current description.
Previous descriptions are kept with timestamps in the metadata's `updates`
history. This command does not rename directories.

```bash
bolt update pathphynder
```

### `bolt archive`

Archive or unarchive a project or experiment. Archived items remain in their
metadata and can be restored. Archived experiments and their descendants are
excluded from `bolt log` reports and review selection.

```bash
bolt archive pathphynder
bolt archive ./phylogeny/pathphynder
bolt archive pathphynder --unarchive
```

Run `bolt` with no subcommand to show command help and the active/archived
project and experiment listing for the current Bolt directory. The listing
searches at most three directory levels below that directory.


## Metadata format

Each project/experiment directory has a hidden `.bolt.yml`. The directory
name is used as the item's name. Projects and experiments both store their
type, description, creation time, archive flag, notes, results, and update
history. Experiments additionally store their current status and review
history. Example metadata:

**Project:**

```yaml
type: project
description: >
  Placing a low coverage S. pneumoniae genome in a phylogeny.
created: 2026-07-01T09:00:00
archived: false
notes:
  - timestamp: 2026-07-02T14:00:00
    text: Initial project setup complete.
results: []
updates: []
```

**Experiment:**

```yaml
type: experiment
description: >
  Testing PathPhynder placement using different reference genomes.
created: 2026-07-09T12:00:00
archived: false
status: in progress
status_description: null
review_timestamp: null
notes:
  - timestamp: 2026-07-10T09:15:00
    text: Tried several input BAM sets; none produced derived SNPs.
results: []
updates: []
reviews: []
```