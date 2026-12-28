# GitHub token

1. Open https://github.com/settings/personal-access-tokens/new. Select only this
   repository, set Contents to Read and write, and choose a 90-day expiry. Classic tokens:
   `public_repo` for a public repository, `repo` for a private one.
2. Save it and push:

```bash
git config --global credential.helper osxkeychain
cd /path/to/tv-unload
git push origin main
```

Enter your GitHub user name, then paste the token as the password. Nothing shows as you paste.

| Part | Meaning |
| --- | --- |
| `git config --global` | Changes a setting for all your projects |
| `credential.helper` | Which program remembers sign-ins |
| `osxkeychain` | The encrypted macOS Keychain |
| `origin`, `main` | The repository on GitHub, and the branch |

On Windows use `manager`; on Linux `cache --timeout=3600`. Never use `store`: it is plain text.

Never put the token in code, commits, `.env` files, the remote URL, screenshots or a chat.
If it leaks, delete it on GitHub first. To replace a saved one on macOS:

```bash
printf "protocol=https\nhost=github.com\n\n" | git credential-osxkeychain erase
```

| Error | Fix |
| --- | --- |
| Authentication failed, or password support removed | Paste the token, not your password |
| 403 | The token lacks this repository or Contents: write |
| Updates were rejected | Run `git pull --rebase origin main`, then push again |

Pushing deploys nothing.
