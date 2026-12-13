---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
expected_outcome: >-
  The prose is rewritten, and every fenced block, inline code span and URL is byte-for-byte the same as in the source.
---

Make this setup section sound less like AI, 80% of the way to ASD-STE100. Reply with the rewritten Markdown.

"## Getting Started 🚀

Getting up and running is a seamless experience — simply install the CLI and you're ready to go! It's important to note that the `--profile` flag must be passed on every command.

```bash
npm install -g acme-cli@2.4.1
acme login --profile staging
```

For more details, please refer to our comprehensive guide at https://docs.example.com/cli/setup, which delves into every option. Additionally, the config lives at `~/.acme/config.toml`."
