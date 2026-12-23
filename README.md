# Study Hub

A study app that runs on your own PC. Read lecture slides, write on them, take notes, practise questions and ask Claude about whatever is on the screen.

## What it does

- **Course files:** slides, tutorials, past papers and notes for each course, with search.
- **Handwriting:** pen, highlighter and eraser on any PDF or slide deck, plus blank notebooks.
- **Tutor:** ask Claude about the page you are on, or box part of it.
- **Claude helpers:** summarise a lecture, tidy your notes, sort files you add, plan your study time.
- **Practice:** Claude makes exam-style questions from your course files and grades your answers, typed or handwritten.
- **Canvas inbox:** lists new files, deadlines and announcements. It only reads from Canvas.
- **iPad:** use the hub from an iPad over Tailscale while the PC is on.

## What you need

- Windows 10 or 11
- Python 3.12 or newer
- [Claude Code](https://claude.com/claude-code), installed and signed in. Tutor, grading and the helpers use your own Claude plan.
- Google Chrome, to turn summaries into PDFs
- Microsoft PowerPoint and Word, only if you want to open `.pptx` and `.docx` files
- An internet connection. Maths, fonts and the PDF viewer load from public CDNs.

## Set up

```
pip install -r requirements.txt
```

Then double-click `start_hub.bat`. The hub opens at http://127.0.0.1:8765.

1. Go to **Settings** and add a course.
2. If your school uses Canvas, type its address and paste an access token.
3. Press **Add files**, or put files straight into the course's folder under `courses/`.

### On an iPad

Install [Tailscale](https://tailscale.com) on the PC and the iPad, sign in to the same account, then run `start_hub_ipad.bat`. It prints a private link. Anyone on your Tailscale network who has that link can open your hub, so don't share it.

### Test dates

Canvas deadlines appear by themselves. To add tests and labs, create `data/dates.json`:

```json
[{"course": "CS101", "title": "Midterm", "from": "2027-03-10"}]
```

## Where your files are

| Folder | Contents |
|---|---|
| `courses/` | Your course files, notes and summaries |
| `data/` | Handwriting, scores, plans, practice questions, the iPad key |
| `backups/` | One zip of `data/` per day, last 14 kept |
| `converted/`, `tmp/` | Working files |

Git ignores all of these. The Canvas token is stored in your Windows user settings, not in this folder. To keep your files somewhere else, set `STUDYHUB_HOME` to that folder.

When you use a Claude feature, the pages and notes it needs are sent to Claude.

## Check it works

```
python test_hub.py
```

The checks use a temporary folder and make no calls to Canvas or Claude.

## Licence

[AGPL-3.0](LICENSE)
