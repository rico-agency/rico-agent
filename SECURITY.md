# Security

## Reporting a vulnerability

Please do not open a public issue for a security problem.

Report it in private: on the repository page, open the **Security** tab and choose **Report a vulnerability**. Say what you ran, on which system and AI tool, what happened, and what an attacker could do with it. Remove anything private from what you paste: code, ticket content, tokens.

You should get a first answer within a week. A fix is released as a new version, and the report is credited unless you prefer otherwise.

Only the latest version is supported.

## What Rico does on your machine

Knowing this helps to judge a report.

- **It writes in three places**: its own folder `~/.rico/`; links and one entry file in the repositories where you ran `rico install`, all hidden through `.git/info/exclude`; and, only on your yes, an MCP server entry in the configuration file of an AI tool, after a backup of that file.
- **It never replaces a file it did not write**, and never rewrites a configuration file that has comments.
- **It runs `git`** to find the repository and to install an optional `post-checkout` hook that links new worktrees.
- **It does not use the network.** The `rico` command downloads nothing and sends nothing.
- **It never stores a token**, installs no tool, and logs in nowhere. Tokens stay in your shell profile or keychain.

## What is outside Rico

Rico installs prompts: agents, skills and commands. They are then run by your AI tool, with that tool's own permissions. What an agent may read, run or send is decided there, not by Rico.

Rico's prompts tell agents to commit, push, publish or comment only after your explicit validation. That is an instruction to a model, not a technical barrier: keep your AI tool's own confirmation prompts on for those actions.

A report about a prompt that leads an agent to act without validation, to leak a secret or to write outside its folders is welcome here. A vulnerability of an AI tool itself belongs to its maintainers.
