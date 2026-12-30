![The exclamation mark falls out of if (!quiet)](img/header.gif)

# tourniquet

tourniquet runs your test or build command and shortens the output. If the command passes, it prints one line, plus up to five new lines if they look like a problem. If the command fails, it finds the lines that your earlier passing runs did not have, and prints up to 20 of them that look most like the cause.

![Report on a failed run of git's test suite](img/git.png)

This is the test suite of git 2.43.0 after one `!` was removed from `builtin/branch.c`. The run printed 497,694 lines and nine tests failed. The report names six of the nine, and shows the message that git no longer prints (`Deleted branch`). Two of the 20 lines are not related to the failure: they contain random temporary file names.

There is nothing to configure for each test tool. tourniquet is a single file of about 600 KB, written in [Blood](https://github.com/anomalyco/blood).

## Install

```
curl -fsSL https://raw.githubusercontent.com/SametAtas/tourniquet/main/install.sh | sh
```

There are builds for Linux and for macOS 15 or later, each for Intel and ARM. The script downloads one file, verifies its checksum and puts it into `~/.local/bin`.

Other tools are also called `tourniquet`, for example a spending limit for the Anthropic API. If one of them is already in that folder, the script stops and changes nothing.

## Usage

Put `tourniquet` in front of the command:

```
tourniquet npm test
tourniquet cargo build
tourniquet make -j8
```

Every run that passes is saved as a good run. A run that fails is compared with the saved ones. In this example a `+` was changed in a small shop project, and 240 tests failed for the same reason:

![Report on a failed npm test](img/npm.png)

- It returns the exit code of the command, so it works in scripts and in CI.
- The full output is saved. The last line of the report says where, and `tourniquet -l 1711` prints the lines around line 1711.
- If the command has never passed, the report shows the lines that look most like an error.
- If a test always fails for a reason you know, `tourniquet --good npm test` saves that run as a good one.

It can also read log files and GitHub Actions runs:

```
tourniquet good.log bad.log     compare the log of a failed run with the log of a good one
tourniquet app.log              find what changed in one log file
tourniquet -f app.log           follow a growing log and report what changes
tourniquet ci                   compare a failed GitHub Actions run with the last good ones
```

`tourniquet --help` lists all options.

## Use with AI agents

Coding agents read the output of the commands they run. The git output above is 5.8 million tokens. The report is 645 tokens (counted with the GPT-4o tokenizer).

For Claude Code, add this to `.claude/settings.json`:

```json
{
  "hooks": {
    "PreToolUse": [
      { "matcher": "Bash", "hooks": [{ "type": "command", "command": "tourniquet hook" }] }
    ]
  }
}
```

The hook puts `tourniquet` in front of test and build commands. If the agent added `| tail` or `| head`, the hook removes it, because tourniquet needs the full output. The hook makes no permission decision, so Claude Code asks you as usual.

For other agents, add a line to `AGENTS.md`:

```
Run tests and builds with `tourniquet` in front, for example `tourniquet npm test`.
```

There is also an MCP server with four tools for log files: `{ "command": "tourniquet", "args": ["mcp"] }`.

## Results

**Failed Kubernetes builds.** 93 failed builds were taken from the public build logs of Kubernetes. The result files of each build say why its tests failed. A build counts as explained if the lines shown contain the reason of every failure in it.

| 20 lines from | builds explained |
|---|---|
| `tourniquet` with three good runs | 90 of 93 |
| `tourniquet` without a good run | 86 of 93 |
| the last lines that contain a word like *error* | 74 of 93 |
| the end of the log | 25 of 93 |

The ranking was developed on 84 other builds, which are not in this table.

**Small code changes.** git, Redis, Django and the Go standard library were each broken ten times by a random change to one line, for example `<` to `<=`. Changes that no test noticed are not counted. The report named a failed test in all 40 cases.

The scripts and the result of each case, including the missed ones, are in [`results/`](results).

## Large log files

`tourniquet app.log` reads one log without a good run to compare it with, and finds the places where the log changed. This log is 2.3 GB of debug output from an nginx test server. One checkout request in it was made to fail:

![Report on a log of 31 million lines](img/checkout.png)

The report takes about 1 second on a 4-core machine with the file in memory. Counting the same lines with `sed | sort | uniq -c` took 76 seconds, and 18 seconds with a version that uses all four cores. The counts are identical.

`tourniquet -f app.log` follows the log of a running server. It reports new kinds of lines, lines that come far more often than before, and lines that stop:

![Live view of a server log](img/live.png)

## How it works

1. Every word that contains a digit is replaced by `#`. `ok 12 in 5 ms` and `ok 13 in 8 ms` become the same kind of line.
2. When a command passes, its kinds of lines are saved in a text file under `~/.cache/tourniquet`. There is one file for each folder and command. The worktrees of a git repository share it.
3. When a command fails, tourniquet keeps the kinds that no saved run has.
4. These are ranked. A line scores higher if it starts like an error message (`FAIL`, `error:`, `panic:`, `TypeError:`), if it has words that no good run has, or if it is next to such a line. Stack frames score lower. A line that is similar to one already chosen moves down the list, so that a single failure does not fill all 20 lines.

## Related tools

[rtk](https://github.com/rtk-ai/rtk) and [snip](https://github.com/edouard-claude/snip) also shorten command output for AI agents. They have a filter for each command and cover many everyday commands, such as `git status`. tourniquet is only for tests and builds. It has no filters and compares a failed run with your own passing runs.

## Limits

- The macOS builds were only tested on GitHub's Mac machines, with a short script.
- There is no Windows build. The Linux build has not been tried in WSL.
- `tourniquet ci` needs the `gh` command. It was tested with recorded answers, not yet with a real failed run on GitHub.
- The hook was tested with the messages that Claude Code sends, not yet in a running session.
- Programs that need a terminal, such as editors, don't work with it.
- Text that is different in every run and has no digits, such as random names, is reported as new.
- Numbers are ignored. If a failure only shows in a number (`took 9 ms`, `took 9000 ms`), it is not found.
- The output of your commands is saved in `~/.cache/tourniquet`, in files that only your user can read. This includes any secrets in the output. `TOURNIQUET_HOME` sets another folder.
- This is the first version, and Blood itself is at version 0.0.26. Please report bugs.

## Build from source

With [Blood](https://github.com/anomalyco/blood) 0.0.26:

```
cd src
blood test
blood build --release --opt z --lto full -o tourniquet
```

## License

MIT
