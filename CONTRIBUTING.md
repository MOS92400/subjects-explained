# How to help

You studied one of these subjects? Then you can make its page better. You don't need to know how to code, only to edit a text file.

Good things to send:

- a mistake you found, with the correct version and a source
- a better example, from your own course or job
- a new quiz question
- a subject that is missing

## Edit a page from the browser

1. Open `more-subjects.js` (or `subjects.js`) on GitHub and click the pencil. GitHub makes a copy for you.
2. Find the subject with Ctrl+F or Cmd+F and change the text.
3. Click "Commit changes", then "Create pull request". Say in one or two lines what you changed and why.

## Shape of an entry

```
["id", "Group", "Name", "What it is", "What it is for",
 [["Idea", "Short explanation"], ["Idea", "..."], ["Idea", "..."]],
 "One concrete example",
 [["Question?", ["answer", "answer", "answer"], 0, "Why this answer is right"], ...]]
```

The number after the answers is the position of the right one, and it starts at 0. The page mixes the answers by itself. Put three ideas and two questions at least.

## Writing

Use short sentences and common words. Many readers learn English as a second language. Give a real example with numbers when you can. Don't copy from a textbook or from slides, and don't post exam questions.

If you know Node.js, run `node --test` before you send your change. If not, no problem, we run it for you.
