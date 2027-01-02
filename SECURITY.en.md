# Security

[Português](SECURITY.md)

Personal portfolio project. Fixes are made only to the current version of `main`.

## How to report a vulnerability

Use [GitHub private vulnerability reporting](https://github.com/samuelmaia-analytics/central-automacao-operacoes/security/advisories/new). Do not open a public issue.

Describe the affected file or function, how to reproduce the problem and what it allows. Do not send passwords, tokens or real personal data. There is no guaranteed response time and no reward.

## What already protects the project

- **Changes to `main`:** only through pull requests, with lint, formatting and tests passing. Force pushes and branch deletion are blocked.
- **Pipefy token:** read from an environment variable, and the `.env` file stays out of Git.
- **Read failures:** if a Pipefy page fails, the incomplete list is discarded. The dashboard switches to sample data and says so.
- **On GitHub:** CodeQL, secret scanning with push protection and alerts for vulnerable libraries are enabled.

## Known limits

- The dashboard has no login. Add access control before using real data.
- Reading from Pipefy was tested with simulated responses, without calling the API.

Checked on January 2, 2027.
