# Comp-BOLT

**Comp** **B**io project **O**rganization, **L**ogging, and **T**racing v0.1.0

Comp-BOLT is a command-line tool for keeping exploratory computational biology work organized. While it is somewhat simple to document what code was run using git and other methods, this is intended to make it easier to document the reasoning, thoughts, and reflections behind analyses in the same place that they are being run. This tool stores project and analysis descriptions, statuses, and notes within hidden files. This creates a dynamic set of timestamped notes that do not need to be edited when you move or rename a directory, and it allows you to render a single markdown file that can decribe the directory structure and contents of a project folder automatically, essentially creating a nice README. The files this tool creates can also be used to quickly see which analyses require followup. For example, when I list my directories in the terminal, I can now have them color coded depending on whether they still need a description, are in progress, or are complete. 

Use `bolt init` to start a project and `bolt new` to create an analysis directory. Projects can contain multiple analyses. Each initialized project or analysis directory gets a hidden `.bolt.yml` metadata file. Add notes and results as you work, review analysis status, and generate a Markdown report with `bolt log`. If you move or rename a bolt directory, your documentation maintains its association to that directory.

## Metadata format

Each bolt directory has a hidden `.bolt.yml` file. Projects and analyses both store their type, description, creation time, archive flag, notes, results, and update history. Analyses additionally store their current status and review history. 


Example .bolt.yml contents for an analysis directory:

```yaml
type: analysis
name: denovo_RNA_assembly
description: Analysis of the various RNA contigs assembled from the different libraries
  of sample 120916
created: '2026-07-28T14:42:30'
archived: false
status: in progress
status_description: null
review_timestamp: null
notes:
- timestamp: '2026-07-29T09:41:49'
  text: final.contigs.120916.masterRNA.fa, all 120916 RNA lib contigs including bleedthrough, assembled with megahit
- timestamp: '2026-07-29T09:45:29'
  text: I'm thinking first cluster contigs, then virsorter, then checkV, then prodigal,
    then functional annotation
- timestamp: '2026-07-29T09:52:48'
  text: cd-hit-est -i data/final.contigs.120916.masterRNA.fa -o cdhit/final.contigs.120916.masterRNA.clustered.fa
    -c 0.95 -s 0.9
- timestamp: '2026-08-03T14:55:50'
  text: these are my thoughts right now
results: []
updates: []
reviews: []
```
Rendered logfile in plain text (including its subdirectories), which can be created without ever editing a text file:

```
Summary

1.denovo_RNA_assembly/
├── 1.cdhit
└── 2.virsorter/
    └── genomad

Experiment Directories: 4
- Complete: 1
- In Progress: 3
- Inconclusive: 0
- Fail: 0

  1.denovo_RNA_assembly

| Description | Status | Last Review Date | Review |
|-------------|--------|-------------------|--------|
| Analysis of the various RNA contigs assembled from the different libraries of sample 120916 | In Progress |  |  |

      Notes

- 2026-07-29 09:41:49: contigs.120916.masterRNA.fa, all 120916 RNA lib contigs including bleedthrough, assembled with megahit
- 2026-07-29 09:45:29: I'm thinking first cluster contigs, then virsorter, then checkV, then prodigal, then functional annotation
- 2026-07-29 09:52:48: cd-hit-est -i data/final.contigs.120916.masterRNA.fa -o cdhit/final.contigs.120916.masterRNA.clustered.fa -c 0.95 -s 0.9
- 2026-08-03 14:55:50: these are my thoughts right now

[notes for the remaining subdirectories]

Log generated: 2026-12-08 14:58:29
```

## Installation

NOTE python 3.8 or higher required. 

On FH cluster run this before installing or updating. This ensures comp-bolt uses the correct python version without having to reload python after loading other software:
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

This installs the `bolt` command on your PATH.

### Bonus
I added this to my ~/.bash_profile so that my directories are color coded based on whether they contain bolt files (magenta) or not (teal), and whether I have marked the analysis as complete or failed and not needing further review (green). This allows me to see when navigating through my directories what I still need to write down documentation for, what I need to revisit, and what is complete.
```
ls() { local b=${1:-.} s= d n st c; for d in "${b%/}"/*/; do [[ -f ${d}.bolt.yml ]] && { n=${d%/}; n=${n##*/}; st=$(sed -n '/^status:/{s/^status:[[:space:]]*//;s/[[:space:]]*$//;p;q}' "${d}.bolt.yml" | tr -d "'\"\r"); c='01;35'; [[ -n $st && $st != "in progress" ]] && c='01;32'; s+="s/\x1b\[01;34m$n\x1b\[0m/\x1b[${c}m$n\x1b\[0m/;"; }; done; s+='s/\x1b\[01;34m/\x1b[01;36m/g'; command ls --color=always -C -w "$(tput cols)" "$@" | sed "$s"; }
```

## Easy Getting Started

For simplest use starting out, use `bolt init`, `bolt new`, `bolt review`, and `bolt log`.


### `bolt init`

Create a new project directory. Examples:

```bash
bolt init "ID002_spneumoniae_phylogeny"
bolt init "ID002_spneumoniae_phylogeny" -d "Placing a low coverage S. pneumoniae genome in a phylogeny"
bolt init .
```

If `-d`/`--description` is omitted, you'll be prompted for a description.

### `bolt new`

Create a new analysis directory inside a project. You can run it from within an existing project or analysis, and analysis directories can be nested. New analyses start with `in progress` status. If the target directory already exists and is not yet tracked, it is adopted as an analysis.

```bash
bolt new "pathphynder"
bolt new "pathphynder" -d "Testing PathPhynder placement using different reference genomes"
bolt new .
```

### `bolt review`

Review an analysis and record its status. Searches the current
project/analysis directory and subdirectories (up to three levels deep) and shows you their status for review.

```bash
bolt review                            # lists every in-progress analysis, e.g.:
                                        #   [1] ./mapping
                                        #   [2] ./phylogeny/pathphynder
bolt review pathphynder                # review a specific analysis by name
bolt review ./phylogeny/pathphynder    # or by relative path, if names collide
```

You'll be prompted for a status (`[c]omplete`, `[p]in progress`,
`[i]nconclusive`, or `[f]ail`) and a short status description. You can review
an analysis multiple times; the full review history is kept, and the most
recent review becomes its current status. Archived analyses are excluded
from review selection.

### `bolt log`

Generate a report from the current project or analysis and its subdirectories (up to three levels deep). The report is printed in markdown format by default, but can be printed in plain text as well. Archived analyses are excluded.

```bash
bolt log                     # report for the current directory
bolt log > report.md         # save the report
bolt log pathphynder         # report for a named child directory
bolt log --plain             # plain text instead of Markdown
```

The report includes a tree showing the structure of directories containing bolt files and each analysis's description, current status, latest review, review history, notes, and saved results. A project report also includes the project description and creation time.


## More Options

### `bolt note`

Add a timestamped note to the current project or analysis.

```bash
bolt note "Received additional sequencing data."
bolt note                 # prompts you to type the note
bolt note -e / --edit     # fix a typo in an existing note (no history kept)
bolt note -v / --view     # print notes for this directory and analyses up to 3 levels below
```

`--edit` lets you select and replace an existing note's text. `--view` displays notes grouped by relative directory.

### `bolt result`

Save multiline text (for example, command output) as a timestamped result within the current project or analysis. Pipe output in, or paste it and finish with Ctrl+D. Results appear in `bolt log` reports.

```bash
some-command | bolt result
bolt result                 # Then prompted to enter or paste text
bolt result --remove        # select and remove a saved result
```

### `bolt update`

Update the description of a project or analysis directory. The command prompts for a new description. Previous descriptions are kept with timestamps in the metadata's `updates` history.

```bash
bolt update pathphynder
```

### `bolt archive`

Archive or unarchive a project or analysis. Archived items keep their metadata and can be restored, but just do not show up in the output of `bolt log` or `bolt review` prompts.

```bash
bolt archive pathphynder
bolt archive ./phylogeny/pathphynder
bolt archive pathphynder --unarchive
```

Run just `bolt` to show command help and a tree of the analysis directories along with their progress status (up to three levels deep).

