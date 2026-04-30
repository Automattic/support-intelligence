Start the Support Intelligence agent for this session.

Before running, check that a `.env` file exists in the current directory. If it doesn't exist, show the contents of `.env.example` and tell the user to copy it to `.env` and fill in their credentials before running again.

If `.env` exists, check whether `ZENDESK_API_TOKEN` and `ANTHROPIC_API_KEY` appear to be filled in (not placeholder values). If either looks empty or is still set to a placeholder, point the user to the relevant line in `.env` and stop.

Once credentials look good, run:

```bash
cd ~/projects/agent && python3 main.py
```

Let the user know the agent will print a report on startup and then check for updates every hour. They can stop it with Ctrl+C.
