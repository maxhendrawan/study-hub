# Study Hub

A study app that runs on your own Windows PC. Read lecture slides, write on them, take notes, practise questions, and ask Claude about whatever is on the screen.

![Home page with a search box and course cards](docs/home.png)

- [What you need](#what-you-need)
- [Install](#install)
- [First-time setup](#first-time-setup)
- [How to use it](#how-to-use-it)
- [Use it on an iPad](#use-it-on-an-ipad)
- [Keyboard shortcuts](#keyboard-shortcuts)
- [Your files and privacy](#your-files-and-privacy)
- [Problems and fixes](#problems-and-fixes)
- [Update](#update)

## What you need

| | Needed for |
|---|---|
| Windows 10 or 11 | Everything |
| [Python 3.12](https://www.python.org/downloads/) or newer | Everything |
| Internet connection | Maths, fonts and the PDF viewer load from the web |
| [Claude Code](https://claude.com/claude-code), signed in to your own account | Tutor, grading, summaries and every other Claude feature |
| Google Chrome | Turning summaries into PDFs |
| Microsoft PowerPoint and Word | Opening `.pptx` and `.docx` files inside the hub |
| Canvas access token | New files, deadlines and announcements from your school (optional) |

Reading, writing on slides and typing notes work without Claude or Canvas.

## Install

1. **Install Python.** On the first screen of the installer, tick **Add python.exe to PATH**.
2. **Install Claude Code** and sign in: open a terminal, type `claude` and follow the steps. Skip this if you don't want the Claude features.
3. **Get the hub.** Press the green **Code** button on this page, choose **Download ZIP** and unzip it. Or use git:
   ```
   git clone https://github.com/maxhendrawan/study-hub.git
   ```
4. **Install the packages.** Open a terminal in the `study-hub` folder and run:
   ```
   python -m pip install -r requirements.txt
   ```
5. **Start it.** Double-click `start_hub.bat`. A black window opens, then the hub opens in your browser at http://127.0.0.1:8765.

Keep the black window open while you study. Close it to stop the hub.

## First-time setup

### 1. Connect Canvas (optional)

Do this before adding courses, so each course can be linked to Canvas when you add it.

1. In Canvas, open **Account**, then **Settings**.
2. Under **Approved Integrations**, choose **New Access Token**. Name it and generate it. Canvas shows it only once.
3. In the hub, open **Settings**. Type your school's Canvas address, for example `canvas.school.edu`, and paste the token.
4. Press **Save token**. The hub checks it and shows **Connected**.

Treat the token like a password: it gives access to your Canvas account. Some schools don't let students make tokens. The rest of the hub still works without one.

### 2. Add your courses

1. In **Settings**, open **Add a course**.
2. Pick the course under **Canvas course** to fill in the details, or leave it on **Not on Canvas** and type a code (like `CS101`) and a name.
3. Press **Add course**. It appears in the sidebar and gets its own folder.

### 3. Add your files

- **From Canvas:** open **Inbox**. Under **New on Canvas**, tick the files you want, check the folder beside each one, then press **Download**.
- **From your PC:** press **Add files**, or drag files onto any page. Claude picks the course, folder and a clear name. If it isn't sure, the file waits in the Inbox for you to choose. Use **Change** or **Undo** if it got one wrong.
- **By hand:** copy files into the course's folder, for example `courses/SEM1/Programming (CS101)/lectures/`, then reload the page.

You can add PDF, PowerPoint, Word, Markdown, PNG and JPEG files.

## How to use it

### Find something

Type in the search box to search file names, typed notes and summaries. On **Home**, the same box can also send a question to Claude: type it and press **Ask**.

Each course page has tabs: **Lectures, Notes, Tutorials, Assignments, Practice, More**. A lecture's slides, summary and notes sit together on one row when the file names contain the same lecture number, like `Lecture 3 - Loops.pdf`.

### Read and write on slides

![A lecture slide with handwriting on it and the tutor open beside it](docs/slides.png)

Open a file and use the bar at the bottom:

- **Pen, Highlight, Erase** and **Undo**. Hold Shift for a straight line. Your writing saves by itself and never changes the original file.
- **Ask:** draw a box around part of the page to ask Claude about it.
- **Find** (or Ctrl+F): search for words in the open slides, PDF, note or summary. Enter goes to the next match. Scanned pages and handwriting can't be searched.
- **More:** download, sticky notes, zoom, hide ink, pin to the course page, and the Claude tools below.

**Download** (under **More**) saves the original file, on a PC or an iPad. **Download with my writing** saves a PDF copy with your handwriting and sticky notes on it.

### Take notes

- **Typed notes beside the slides:** open a file and press **Notes**. `$x^2$` becomes maths. **Link page** adds a link back to the slide you are on.
- **Handwritten notebook:** on the course page, open **Notes**, type a name, choose lined, grid or blank, then press **New note**. Need more room? **More**, then **Add 5 pages**.
- **Tidy my notes** (under **More**): Claude turns your writing on that file and your typed notes into one clean page. It is saved as a new file, so your originals stay. One run covers 20 written pages.

### Ask the tutor

Press **Tutor**, type a question and press **Ask**. Claude knows which file and page you have open.

- **Add image** sends a photo of your work. Ctrl+V pastes a picture.
- **More**, then **Send a picture of the page**, helps with diagrams and handwriting.
- **More**, then **Make animation**, builds an interactive explainer. This takes a few minutes.
- With an assignment open, **Hints first, no full answer** is on. Untick it if you want the full solution.

Chats are saved for each course. When you come back to a course, its last chat is there and you can carry on. **New** starts a fresh one, and **Past chats** lists the earlier ones. Pictures you send are not kept in the saved chat.

Questions and answers are also saved in the course's `summary` folder, in a file called `<course> Q&A.md`.

### Summarise a lecture

Open the lecture, press **More**, then **Summarise**. You can keep working: a card tells you when it is ready. The summary appears on the lecture's row, and a PDF copy goes in the course folder.

### Practise

![A graded practice question showing the score, the mistake and the working](docs/practice.png)

1. Open **Practice** and pick a course.
2. Press **Make questions**. Say what they should cover, or leave it empty to work on your weak topics. Claude bases them on your course files, so add some first.
3. Open the set. Answer by hand, or press **More** for typing or a photo. Multiple choice questions show answers to pick from.
4. Press **Grade** (or **Check** for multiple choice). You get a score and a list of mistakes.
5. Press **Show answer** for the worked solution, then **Next**.

**Notes** at the top opens the slides that teach the method. **Topics** lists every question, with filters for ones you haven't tried or scored below 70% on. Topics you often lose marks on appear under **Work on these**.

Claude can make mistakes, in questions and in grading. If an answer looks wrong, check it against your lecture notes.

### Plan your week

**Plan** shows Canvas deadlines, tests, announcements and a to-do list.

To get a study plan, open **Make a plan**, tick when you are free, add anything to focus on, then press **Make plan**. Remove what you don't want and press **Use this plan**.

To show tests and labs that aren't on Canvas, make a file called `dates.json` in the `data` folder:

```json
[
  {"course": "CS101", "title": "Midterm", "from": "2027-03-10"},
  {"course": "CS101", "title": "Lab 2", "from": "2027-03-15", "to": "2027-03-19", "sure": false}
]
```

`to` is for a range of days. `"sure": false` marks the date as not confirmed.

### Start a new semester

In **Settings**, open **Add a semester**. Give it a name and a folder name that starts with `SEM`, like `SEM2`. Switch between semesters with the menu at the top of the sidebar. A course code can only be used once across all semesters.

## Use it on an iPad

The PC must be on, with the hub running.

1. Install [Tailscale](https://tailscale.com) on the PC and the iPad. Sign in to the same account on both.
2. On the PC, close the hub if it is open, then double-click `start_hub_ipad.bat`.
3. The black window shows an **iPad link**. Type it in Safari on the iPad. You only need to do this once.

Once you use an Apple Pencil, fingers only scroll. Tap with two fingers to switch the eraser on or off.

The link contains a secret key. Anyone on your Tailscale network who has it can open your hub, so don't share it. To get a new key, stop the hub, delete `data/ipad_key.txt` and start it again.

## Keyboard shortcuts

| Key | What it does |
|---|---|
| P / H / E | Pen, highlighter, eraser |
| N | Sticky note |
| B | Box part of the page and ask |
| ← → | Change page |
| Ctrl+F | Find in the open document |
| Ctrl+Z | Undo ink |
| M | Show or hide the sidebar |
| Q | Topics in Practice |
| Ctrl+Enter | Send to the tutor |
| Esc | Put the tool away, or close the tutor |

## Your files and privacy

| Folder | What is in it |
|---|---|
| `courses/` | Your course files, notes and summaries |
| `data/` | Handwriting, tutor chats, scores, plans, practice questions and the iPad key |
| `backups/` | One zip of `data/` per day, newest 14 kept. Course files are not included |
| `converted/`, `tmp/` | Working files |

- Everything stays on your PC, except what you send to Claude. When you use a Claude feature, the question, pages and notes it needs go to Claude under your own account and count towards your plan's limits.
- The hub only reads from Canvas. It never submits or changes anything there.
- The Canvas token is kept in your Windows user settings (`CANVAS_TOKEN`), not in this folder.
- Git ignores all the folders above, so they are not uploaded if you share your copy.
- To keep your files somewhere else, set the Windows environment variable `STUDYHUB_HOME` to that folder before starting the hub.

## Problems and fixes

| Problem | Fix |
|---|---|
| `python` is not recognised | Install Python again and tick **Add python.exe to PATH** |
| `No module named flask` | Run `python -m pip install -r requirements.txt` in the hub's folder |
| "The hub is already running" | Close the other black window first |
| The tutor or grading fails | Open a terminal, type `claude` and check you are signed in. Then restart the hub |
| PowerPoint or Word files don't open | They need Microsoft Office on the PC. Or save the file as a PDF and add that |
| "Canvas refused this token" | It expired or was mistyped. Make a new one and save it in Settings |
| A course says "not linked to Canvas" | Courses can only be linked when you add them. Connect Canvas first, then add the course |
| The iPad can't connect | Check that Tailscale is on for both devices and that you started `start_hub_ipad.bat` |

## Update

- **With git:** run `git pull` in the folder.
- **With the ZIP:** download it again and copy the new files over the old ones.

Then run `python -m pip install -r requirements.txt` and restart the hub. Your `courses` and `data` folders are not touched.

To check that everything works, run `python test_hub.py`. It uses a temporary folder and makes no calls to Canvas or Claude.

## Licence

[AGPL-3.0](LICENSE)
